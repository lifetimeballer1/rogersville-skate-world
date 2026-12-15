# SWARM3 2026-12-14 — Entrance sign visibility gate (design decision spec)

Scope: junction `rogersville-world` only, HEAD `726782d` (verified this pass:
`git rev-parse --short HEAD` = `726782d`; boss batch2a tip). Cloud/light —
no code edits, no browser. This spec **decides** the two boss calls left open
in `SWARM3_20261214_entgate.md` §4.1/§4.2 (whole-group vs subgroup; sign in
skate/title) and re-prices the per-sign 3-way split rejected there. Parent
gate mechanics (single coupled helper, three toggle points) are entgate §2,
unchanged; sibling geometry `SWARM3_20261214_barricade.md`, actors
`SWARM3_20261214_hollowextra.md` §5. Diff snippets are **NOT applied**.

## Verdict: DECIDED — 2-way split (B): signage always visible, barricade subgroup survival-only

Gate only the barricade subgroup (concrete jerseys + burned car + steel/rust
trim) with its 4 colliders, coupled through entgate's one helper. Town sign,
quarantine board and bridge board — planes, backings, posts, feet — stay
visible in title, timed and free skate. Rationale in one line per side:

- **For keeping signage:** the batches already segregate exactly this way
  (§2) — the 2-way split costs a partition at one loop, zero new meshes, and
  every gated mesh's backing/posts are *not* orphaned (no blank boards, no
  floating posts). The town sign is place identity at the west limit and the
  title screen's backdrop subject (`game.js:7034-7040`, §3).
- **Accepted cost:** the QUARANTINE board becomes a ghost prop in skate modes
  (§3) — text announcing a closure whose barricade is gone. Priced, rated
  medium/cosmetic, and explicitly *not* cured in M; the cure (per-sign 3-way
  split, §4 option C) is priced and rejected for M with a named revisit
  trigger (§6).

Boss ratification needed on exactly one point: accepting the ghost
QUARANTINE board in skate/title. Everything else follows from the batch
structure. If that point is rejected, option C is the fallback — not
whole-group A (A also loses the town sign, which is the valuable half).

## Glossary (6)

- **Signage set** — always-visible meshes: 3 text planes + wood backings +
  green posts/feet + ground skirt (6 children today). Town furniture, not a
  survival prop; **zero colliders in every mode**.
- **Barricade set** — survival-only meshes: concrete/burnt/steel/rust batches
  (4 children) + exactly 4 colliders. The only gated set.
- **Mode gate / coupling invariant** — `barricade.visible ⇔
  extraColliders.length === 4 ⇔ survival`, written only by entgate's single
  `setEntranceGate(on)` helper. The sign half of the invariant does not
  exist: signage visibility is constant, so it cannot diverge.
- **Ghost prop** — a visible mesh whose gameplay referent is gated away
  (QUARANTINE board after the barricade hides). Cosmetic unless it implies a
  blockage the player must obey (§3 rating).
- **XOR divergence** — visible-without-collider or collider-without-visible
  for the *barricade* set (entgate §Glossary). Impossible for signage (no
  colliders ever).
- **3-way split** — per-sign batch duplication (town / quarantine / bridge
  each own wood+green) so boards gate independently. Priced §4, rejected
  for M.

## 1. Mode matrix under this decision

| Screen/mode | Signage set | Barricade set | extraColliders | Notes |
|---|---|---|---|---|
| Title (fresh load) | **on** | off (init default) | 0 | Backdrop keeps sign+boards; road visibly open (§3 phone caveat) |
| Timed 2:00 / free skate | **on** | off | 0 | Player spawns downtown (`game.js:6737`); entrance met only riding west |
| Survival play | on | **on** | 4 | Unchanged from today |
| Paused / over | frozen as left | frozen as left | as left | Entgate §1.3.4: no write in finish paths; next `startRun` (`:5878`) resyncs |

## 2. Batch audit — material segregation *is* the 2-way split (HEAD `726782d`)

`web/entrance.js` `createEntrance` (`:162-288`) builds one flat group
`rogersville-entrance` (`:163-164`, added to scene `:280`; hide-loop
exclusion by that name at `game.js:7027` — frozen invariant). `Batch`
(`:112-146`) merges geometries per colour into one mesh (`:134-145`); the
merge loop is `:269-272`. Children today: **10** (3 planes + 6 batches +
skirt; `drawCalls: group.children.length` `:286`).

| Child | Built where | Geometry fed in | Set |
|---|---|---|---|
| town-sign plane "ROGERSVILLE" | `:179-184` (tex `:173-177`) | — | Signage |
| quarantine plane | `:242-246` (tex `:237-240`) | — | Signage |
| bridge plane "BRIDGE OUT" | `:259-263` (tex `:255-257`) | — | Signage |
| wood batch (`MAT.board`) | `:186`, built `:269` | **all 3 backings**: town `:187`, quarantine `:247`, bridge `:264` | Signage (shared) |
| green batch (`MAT.post`) | `:189` | **all 3 post sets**: town `:190-194`, quarantine `:248-249`, bridge `:265-266` | Signage (shared) |
| skirt batch | `:274-278` (built outside loop) | town-sign feet only `:275-276` | Signage |
| concrete batch | `:200` | 3 jerseys `:209-211` only | **Barricade** |
| burnt batch | `:201` | burned car body/cab/wheels `:219-225` only | **Barricade** |
| steel batch | `:202` | hood rail `:228` only | **Barricade** |
| rust batch | `:203` | car trim `:229` only | **Barricade** |

Load-bearing findings:

1. **Clean alignment.** Concrete/burnt/steel/rust `Batch` instances receive
   *only* barricade boxes — material ≠ gating set today, but the instance
   boundaries coincide with the semantic split, so subgrouping needs no
   geometry rework: partition the `:269-272` loop targets.
2. **Wood/green cross all three signs.** Any option that gates one board
   without the others (C, or hiding planes alone) strands blank backings and
   bare posts — entgate §4.2 priced this; §4 re-prices with counts.
3. **Skirt is signage-only but loop-orphaned** (`:274-278`, explicit
   `group.add`). A partition that only edits the `:269` loop silently leaves
   it flat on the outer group — visually correct (always visible) but the
   spec must name it, or a later "clean-up" re-parents by loop membership.
4. **Colliders already split by set.** Pushes occur only at `:212` (3 jersey
   footprints, inside the jersey loop `:207-213`) and `:230` (car). Sign
   posts/backings/skirt push **nothing** — signage has no collider to couple,
   in any mode, today or under the gate. Player walk-through of sign posts
   is pre-existing in survival too; the gate neither creates nor fixes it.

Current game-side anchors (HEAD `726782d`, shifted from entgate's `93fc92e`):
`extraColliders` decl `game.js:2426`; only push `:6959` in `initSurvival`
(`:6917-6961`), never cleared; player consumes behind length gate `:6389`
via `pushOutExtra` (`:3853-3855`); toggle precedent is loot — hidden at init
`:6932`, shown `startSurvivalMode:5905`, hidden `stopSurvivalMode:5990`;
dispatch `startRun:5878`; `quitToTitle:6043-6045` delegates to
`stopSurvivalMode` (no own write); hide-loop exclusion `:7025-7028`.

## 3. Which signage stays, and the ghost-prop price

| Board | Referent gated away? | Skate/title value | Confusion | Rating |
|---|---|---|---|---|
| Town sign `:179-194` | No — it *is* the landmark | Title backdrop subject (camera parked at spawn facing it, `game.js:7034-7040`, board faces west `entrance.js:181`); west-limit identity when riding US-72 west in timed/free (skate spawn is downtown, `:6737-6751`, so this is exploration value, not spawn framing) | Sub-line "NO FUEL · NO POWER · NO HELP" (`:176`) is survival fiction in a mode with working vehicles — but read as weathered flavour on a shoulder sign, never as an instruction; posts already walk-through in all modes today | **Low — keep** |
| QUARANTINE `:242-249` | **Yes** — the barricade it announces | Narrative dressing at the exact spot the barricade stood; on title it hints the survival set piece exists | "TOWN CLOSED" beside a visibly, drivably open road. No blockage is implied that the eye doesn't immediately refute; no collider backs it either way | **Medium, cosmetic — accepted in B, cured only by C** |
| BRIDGE OUT `:259-266` | No — unchanged by the gate | Weaver Branch warning dressing 80 m east (`:252`) | Pre-existing in every mode today, gate or not; not this spec's problem to price beyond noting it | Low (pre-existing) |

Phone caveat on the title value (honest bound): the title lane
(`SWARM3_20261214_title.md` Gap 3) found the 390×844 panel + 58% dim hide
most of the town behind the card, entrance included. Sign retention buys
the desktop title and the in-world west-edge landmark; it does **not** fix
the phone first impression and must not be sold as doing so.

## 4. Options table (recommendation: B)

Draw counts are entrance children; renderer skips invisible subtrees
(including shadow pass), so "skate draws" = always-on children.

| Option | Diff (sketch) | Survival draws | Skate/title draws | Look / risk |
|---|---|---|---|---|
| **A. Whole-group gate** (entgate default) | `game.js` only (~10 lines); no `entrance.js` change | 10 | 0 | Loses town sign + all boards in skate/title; title backdrop = empty US-72 (`entgate §1.3.5`). Smallest diff, worst fiction |
| **B. 2-way signage/barricade ✅** | `entrance.js`: subgroup group for concrete/burnt/steel/rust at loop `:269-272`, return it, fix `drawCalls` count `:286` (~8 lines); `game.js`: entgate helper toggles `barricade.visible` + colliders (~10 lines, 3 call sites §5) | 10 (unchanged) | 6 (3 planes+wood+green+skirt; saves 4) | Sign/title identity kept; QUARANTINE ghost accepted (§3). No orphan geometry: every sign keeps plane+backing+posts+feet together |
| **C. 3-way per-sign split** | Duplicate wood×3+green×3, retarget 9 box sites (`:187,190-194,247-249,264-266`), grow merge loop 6→10 batches (~20–30 lines touched) | **14** (+4 draws forever, incl. survival) | 4 (town set only) | Only buys: quarantine+bridge boards also hide in skate. Rejected for M — pays permanent draws + churn across every sign site to cure one cosmetic board; revisit trigger §6 |

Implementation note for B (choose at patch time, spec-neutral): a named
`barricade` THREE.Group nested in `group` (one-line toggle; must fix
`:286` to count recursively or `entrance_test.html:115,160-167`
under-reports 10→6 — proof §7.4) **or** a flat returned mesh array toggled
in a loop (children/`drawCalls` untouched, helper +3 lines). Either is B;
do not mix both. Subgroup default-visible inside `createEntrance`
(`entrance_test.html:114,122` expects a rendered set piece); `game.js`
init applies gate-off, mirroring loot `:6932`.

## 5. Slice order vs entgate M

This spec is a **variant decision inside entgate M, not a new slice before
it**:

1. **Boss ratifies §3's one point** (ghost QUARANTINE accepted) — or picks C.
2. **M+B lands as one patch** (`entrance.js` partition + `game.js` helper
   per entgate §2, barricade-subgroup form): init default-off replaces the
   unconditional push `:6959`; `setEntranceGate(true)` beside loot-show
   `:5905`; `(false)` beside loot-hide `:5990`, unconditional in stop
   (never keyed on `state.survival` — entgate §1.3.2). No writes in
   `quitToTitle`/`finishSurvival*`. Passes §7.
3. **Entgate §4.3 slot decision** (close/widen/leave the 0.5 m gap) —
   bundled with M only if "close"; orthogonal to signage. Unchanged.
4. **Hollowextra S1/S2 after M** (chase/spawn `pushOutExtra`) — never
   before, so Hollow can't wire into skate colliders. Unchanged.
5. **Ped masking (entgate §3.2/L)** — independent, not bundled. Unchanged.

## 6. Top risks

1. **Ghost QUARANTINE becomes the review failure.** Counters pass, captures
   show "TOWN CLOSED" over open road in timed mode. Mitigated only by boss
   ratification above; revisit trigger for C: first playtest/capture where a
   tester reads the board as a blockage or asks why the town is "closed" in
   skate. Until then C stays rejected — do not gold-plate.
2. **`drawCalls` under-count (B-group form).** `:286` counts direct children;
   nesting 4 meshes in a subgroup reports 6. `entrance_test.html` stats and
   any perf budget reading it go blind unless the same patch counts
   recursively (§7.4 asserts 10).
3. **Skirt orphan forgotten.** `:274-278` builds outside the merge loop; a
   partition edit that assumes "loop = all batches" misfiles it. Named in
   §2 finding 3 — proof greps its parent (§7.4).
4. **XOR divergence / restart duplication (carried from entgate §5).**
   Second writer to `barricade.visible`/`extraColliders`, or push-without-
   `length = 0` clear on `R`/again restarts. Single helper is the mitigation;
   §7.1/7.3 assert both.
5. **Overselling the title.** On the primary phone target the panel covers
   the backdrop (title lane Gap 3); if B is justified to the boss as a phone
   title fix it fails its own acceptance view. Justify B on desktop title +
   in-world landmark (§3), verify phone honestly (§7.5).

## 7. Proof bar (binding; assertions to run, not results — no browser this lane)

1. **Gate state machine.** Fresh load: `barricade.visible === false`,
   `extraColliders.length === 0`, signage children visible (3 planes +
   wood/green/skirt meshes `visible`), `pushOutExtra` probes at jersey
   centre `(1540,-2412.6)` and car centre `(1540,-2420)` return no hit.
   Survive start: all flip (`visible`, length 4, hits). Quit-to-title /
   timed / free start: flip back. **XOR assert every transition:
   `barricade.visible === (hit at either centre)`**; signage visible in
   *every* state, asserted separately so a whole-group regression fails loud.
2. **Behaviour.** Scripted US-72 x=1540 crossings, skate: ≥20 traffic
   crossings, rendered incursion 0 (entgate §Glossary form); player crosses
   the former line — no bail, no hitAny slow. Survival: head-on jersey/car
   outcomes identical to pre-change. Ped counters reported separately per
   mode (entgate §3.2 residual unchanged, not laundered).
3. **Restart idempotency.** Survive → `R` ×3 → again: push-out delta at a
   jersey face equals single-collider value each time; gate matches mode
   after each (entgate §7.3).
4. **Static audit.** Grep `entrance.*visible|extraColliders|barricade` in
   `web/`: writers = helper + init-default only; wood/green box sites
   (`entrance.js:187,190-194,247-249,264-266`) untargeted by any gate (C not
   taken); skirt mesh parent is the always-visible group; `drawCalls`
   counts 10 in survival via `entrance_test.html:115,160-167` with
   `colliders.length === 4` and full set piece rendered.
5. **Acceptance views.** Before/after at the entrance in title, timed and
   survival (desktop counters supporting); 390×844 phone spot-check
   title → free skate → survive crossing x=1540 each way, screenshot per
   mode — phone is acceptance per repo rules, desktop alone never closes M.

---
Skipped: no browser/device run (lane), so mode-matrix rows are code-traced
from `entrance.js` + `game.js:2426,3853,5878,5905,5990,6389,6932,6959,7027,
7034-7040,6737` at `726782d`; traffic GLB widths and US-72 width at the
south gap not re-measured (entgate §3 numbers stand); BRIDGE OUT passability
not adjudicated (pre-existing, §3). Unresolved: boss ratification of the
ghost QUARANTINE board (§Verdict) — the single open call. Risk: anchors rot
with `game.js` churn — re-grep by symbol at apply time.
