# SWARM3 2026-12-14 — Entrance mode-gate implementation spec (hollowextra slice M)

Scope: junction `rogersville-world` only, game HEAD `93fc92e` (verified this
pass: grep of `docs/coverage/` pins `93fc92e`; every anchor below re-grepped
at this tree — re-grep by symbol before patching, `game.js` churns). Lane:
cloud/light — no code edits, no browser. Diff snippets are **NOT applied**.
Parent: `SWARM3_20261214_hollowextra.md` §5 (mode gate named there, spec'd
here), geometry sibling `SWARM3_20261214_barricade.md`, actor sibling
`SWARM3_20261214_trafcollide.md`. Hollow `pushOutExtra` wiring (S1/S2 in
hollowextra) is *not* this spec; §6 notes the interaction order only.

## Verdict: SPEC READY — one coupled helper, three toggle points, zero new state

Gate entrance meshes + `extraColliders` together, survival-only, through a
single `setEntranceGate(on)` helper called from exactly the two existing
mode functions (`startSurvivalMode` beside loot-show `:5877`,
`stopSurvivalMode` beside loot-hide `:5962`), plus an init default-off.
`quitToTitle` needs **no** new write — it already delegates to
`stopSurvivalMode` (`:6014-6015`); putting the write in `quitToTitle` too
would be a second, divergent path. `finishSurvival`/`finishSurvivalDeath`
also need none for correctness (no update loop runs in `over`, `:6156`),
documented in §2.3 rather than patched by reflex. After the gate, skate-mode
traffic crossings of US-72 at x=1540 have **0 rendered incursions** (was:
centre threads the 0.5 m slot with both flanks clipping jersey 3 and the
car on every pass, §3) and the skate player meets no invisible wall and no
orphan barricade. Three boss calls remain (§4): whole-group vs subgroup,
sign visibility in skate/title, close vs widen the 0.5 m slot. Default
recommendation: subgroup gate if the boss wants the sign/title backdrop
kept (cheap — the barricade batches are already material-segregated,
§4.1), whole-group otherwise; close the slot.

## Glossary (6)

- **Mode gate** — coupled boolean: entrance meshes visible **iff**
  `extraColliders` non-empty **iff** survival. Both halves move in one
  helper call; neither half is ever written alone.
- **Extra collider** — `{pts}` footprint in `extraColliders`
  (`game.js:2409`, `const`, filled `:6908`): 3 jerseys
  (`entrance.js:212`) + burned car (`:230`). The only contents, ever
  (grep: 5 hits total — decl `:2409`, loop `:3838`, length gate `:6360`,
  push `:6908`, comment `:3834`).
- **Jersey slot** — 0.5 m gap, jersey-3 south face y −2417.2 to car north
  face y −2417.7; US-72 centreline y −2417.5 (`entrance.js:198`) passes
  through it. Irrelevant in skate after the gate; survival-only question
  (§4.3).
- **XOR divergence** — the failure this spec exists to prevent: meshes
  hidden but colliders live = invisible wall; meshes shown but colliders
  dead = walk-through visual. One helper, one write site per direction.
- **Subgroup** — barricade-only meshes (concrete jerseys, burnt car,
  steel/rust trim — batches at `entrance.js:200-203,209-230`) gated while
  sign/quarantine/bridge boards stay always-visible. Requires
  `createEntrance` to return the subgroup (§4.1); whole-group needs no
  `entrance.js` change at all.
- **Rendered incursion** — actor body ∩ footprint **and** the footprint's
  meshes visible. A geometry-only probe false-fails skate after the gate
  (traffic centres still cross the former footprint coordinates — over
  empty road). All proof counters in §7 use the rendered form.

## 1. Current entrance lifecycle audit (HEAD `93fc92e`, file:line)

### 1.1 Build (once, unconditional, never torn down)

| Stage | Where | Behaviour today |
|---|---|---|
| Construct | `entrance.js:162-288` `createEntrance` | One group `rogersville-entrance` (`:163-164`) added to scene `:280`; sign board `:179-184`, quarantine board `:242-246`, bridge board `:259-263` as individual meshes; posts/backings merged per material into green/wood batches shared across all three signs (`:186-194,247-249,264-266`); jerseys/car/trim merged into concrete/burnt/steel/rust batches, barricade-only (`:200-203,209-230`, built `:269-272`); skirt `:274-278`. Returns `{group, colliders, spawn, drawCalls: group.children.length}` (`:282-287`) — ≈10 children (3 boards + 6 batches + skirt), exact count from `entrance_test.html:115` |
| Colliders created | `entrance.js:212,230` | Exactly 4: jerseys hx 0.4 hy 1.5 at y −2409.5/−2412.6/−2415.7 (x 1539.6–1540.4; continuous wall y −2408.0…−2417.2), car hx 0.95 hy 2.3 at y −2420 (x 1539.05–1540.95, y −2422.3…−2417.7). Sign/quarantine/bridge posts: **no colliders** (`:190-194,248-249,265` are meshes only) |
| Init | `game.js:6868-6910` `initSurvival`, called unconditionally at `:6978` | `createEntrance` `:6870`; `survival = {…, entrance, spawn: entrance.spawn}` `:6906-6907`; `extraColliders.push(...entrance.colliders)` `:6908` — **the only push, never cleared anywhere**; `window.__rsw.survival` `:6909`. Group `visible` never written → default `true` from load, in every mode, including title |
| Hide-loop exclusion | `game.js:6974-6977` | `townMeshes` capture excludes `o.name !== 'rogersville-entrance'` before `initSurvival()` — the Blender-load hide set can never hide the entrance. Invariant the gate must preserve (name unchanged) |

### 1.2 Consumers (who sees the always-on state)

| Consumer | Site | Skate today | Survival today |
|---|---|---|---|
| Player collision | `game.js:6360-6372` (`extraColliders.length` gate → 3-sample `pushOutExtra` `:6362`, bail/halve `:6368-6371`) | **Live**: skater/cars collide with a survival set piece; bail on hit | Live (intended) |
| `pushOutExtra` itself | `:3836-3872`, loop `:3838`, inside-eject `:3866`; exposed on `window.__rsw` `:2420` | Live for any probe caller | Live |
| Hollow | chase `:6819`/spawn `:6774` call building `pushOut` only | n/a (swarm updates only in survival `:6472`) | **Ignores extras** — hollowextra S1/S2, separate slice |
| Traffic (12) | parametric centreline `:1847-1848`, cruise 7–12 m/s `:1754`, lengths `CAR_LEN` `:1516` (4.9–5.9 m); updated only non-survival `:6486`, hidden in survival `:6483-6484` | **Threads the slot every US-72 x=1540 crossing** (§3); 0 collision calls | Hidden + frozen — moot |
| Peds (8) | `PED_OFFSET=3.2` `:1906`, offset point `:1948-1949`, side by parity `:2009`, `updatePedestrians(dt)` unconditional `:6488`, freeze <2.5 m `:2038`, relocate `:1964-1980` | Offsets cross former footprints, but meshes+colliders live → rendered clip (§3.2) | Same clip (§3.2) |

### 1.3 Toggle-point inventory (every mode transition, grep-verified)

`startRun` is the single dispatcher: computes
`isSurvival = survivalMode === true && !!survival` (`:5803`), sets
`state.survival` (`:5804`, default `false` `:110`), places the player
(`:5839`), then `if (isSurvival) startSurvivalMode(); else stopSurvivalMode();`
(`:5850`). Callers: survive/play/free/over-free buttons (`:4065-4067,4071`),
restart/again preserving mode (`:4069-4070`), `R` key (`:4006`), `Enter`
from title ⇒ survival (`:4010-4011`). Inside the two mode functions the
existing coupled-visibility precedent is loot: show `:5877` / hide `:5962`,
both created hidden at init (`loot.group.visible = false` `:6883`) — the
gate mirrors this pattern exactly.

1. **`startSurvivalMode` (`:5868-5956`) — gate ON here.** Runs fresh and on
   every same-mode restart (incl. `R` mid-survival): must be idempotent
   (§2.2).
2. **`stopSurvivalMode` (`:5958-5968`) — gate OFF here.** Called from
   `startRun` non-survival (`:5850`) and from `quitToTitle`. Note the
   `state.survival` timing differs by path: `startRun` sets it `false`
   *before* the call (`:5804` → `:5850`); `quitToTitle` calls stop while
   still `true`, then clears it (`:6015-6016`). **The gate write must be
   unconditional-off in stop, never keyed on `state.survival`** — a
   mode-keyed write diverges between the two paths.
3. **`quitToTitle` (`:6008-6026`) — no own write.** Delegates:
   `if (state.survival) { stopSurvivalMode(); … }` (`:6014-6018`).
   `quit-btn`/`over-quit-btn` (`:4072-4073`) from pause/over — update loop
   not running in either state, so no mid-tick swap exists.
4. **`finishSurvival` (`:6066-6098`) / `finishSurvivalDeath`
   (`:6105-6139`) — deliberately no gate write.** Reached via
   `finishRun` (`:6037-6039`) during `update` (timer `:6178`, death
   `:6187`, swarm `:6833`); they hide HUD (`:6079`/`:6119`) and clear the
   swarm but neither calls `stopSurvivalMode` nor hides loot. In `over`,
   `update` early-returns (`:6156-6159`): no player push, no traffic/ped
   update — entrance staying visible+live behind the results screen is
   inert, and the next `startRun` (again `:4070`) re-dispatches `:5850`
   and re-syncs the gate regardless of mode. Adding gate-off here would
   only buy over-screen cosmetics at the price of a mid-update write;
   spec says leave it, assert it inert in §7.
5. **Title / fresh load — init default must be OFF.** `state.mode='title'`
   (`:6992`), player parked at survival spawn (`:6984-6989`), no
   start/stop ever called. Today the entrance renders behind the title
   (camera at the entrance, `:6983` comment). Gate-off-at-init removes it
   from the title backdrop — a boss-visible consequence, priced in §4.2.
6. **Pause/resume (`:5976-6006`) — no toggle.** Mode unchanged; gate
   unchanged. Correct as-is.
7. **Pre-init / failed town load.** `startRun` with `!survival` forces
   `isSurvival=false` (`:5803`) and calls `stopSurvivalMode`, whose
   survival block is already null-guarded (`:5960`). The helper carries
   the same guard (§2.1) so this path stays a safe no-op.

## 2. Gate spec (diff snippets NOT applied)

### 2.1 The helper — `web/game.js`, beside `pushOutExtra` (`:3872`) or the mode functions

```js
// NOT APPLIED — anchors at 93fc92e; re-grep symbols before patching.
// Entrance meshes + colliders move together, survival only (hollowextra M).
// extraColliders is const (:2409) and consumers read the live array
// (:3838 loop, :6360 length gate), so swap in place — never reassign.
function setEntranceGate(on) {
  const e = survival && survival.entrance;
  if (!e) return;
  e.group.visible = on;                       // subgroup variant: e.barricade.visible (§4.1)
  extraColliders.length = 0;
  if (on) extraColliders.push(...e.colliders);
}
```

Why in-place clear-then-push, not push-alone: `startSurvivalMode` fires on
every survival `startRun` incl. mid-run `R` restart (`:4006`). Push-alone
duplicates the 4 refs (4→8→12…); `pushOutExtra` applies each hit
sequentially against the accumulating delta (`:3848,3867`), so duplicates
double-push and can eject through the far face. `length = 0` first makes
ON idempotent and OFF a clean empty. The source array
`survival.entrance.colliders` is never mutated (spread copies refs), so
`entrance_test.html:114-115,163-167` (`colliders.length === 4`) is
untouched. No consumer caches the array (grep §Glossary) — swap timing is
safe: toggles run synchronously inside `startRun`/`quitToTitle`, never
mid-`update` (frame loop `requestAnimationFrame(frame)` `:6935` runs
`update` only between runs).

### 2.2 The three call sites (total game.js diff ≈ 10 lines)

```js
// NOT APPLIED
// (a) initSurvival — replace the unconditional push (:6908); default OFF
//     mirrors loot.group.visible = false (:6883):
  survival = { hud, entrance, night, loot, objectives, spawn: entrance.spawn,
    lastObjective: -1, cycle: 0, banked: 0, swarm };
- extraColliders.push(...entrance.colliders);
+ entrance.group.visible = false;   // setEntranceGate(true) at first survival start

// (b) startSurvivalMode — beside loot show (:5877):
  survival.loot.group.visible = true;
+ setEntranceGate(true);

// (c) stopSurvivalMode — beside loot hide (:5958-5962), inside if (survival):
    survival.loot.group.visible = false;
+   setEntranceGate(false);         // unconditional — §1.3.2
```

The helper's own null-guard makes (c) safe even though
`stopSurvivalMode`'s block is survival-guarded — keep the call inside the
guard anyway, matching `:5963` swarm-clear placement.)

No change to the player pass (`:6360` length gate already no-ops on empty,
exactly as it did pre-`initSurvival` historically), none to
`pushOutExtra`, none to `quitToTitle`/`finishSurvival*` (§1.3.3–4), none to
the hide-loop exclusion (`:6976` name check — group name frozen).

### 2.3 Interactions priced, not hidden

- **Hollowextra S1/S2 (later slice):** adding `pushOutExtra` to Hollow
  chase/spawn composes for free — in skate the list is empty and the swarm
  doesn't update (`:6472`); in survival the list is live. Gate must land
  *with or before* S1, never after, or S1 briefly wires Hollow into
  skate-visible colliders (harmless today, wrong invariant).
- **Shadow/render cost:** `visible=false` removes the group from render
  *and* shadow pass — skate saves ≈10 draw calls (whole-group) or 4
  (subgroup: concrete/burnt/steel/rust) vs today. Survival cost unchanged
  (P6, §7).
- **`entrance_test.html`:** calls `createEntrance` directly and expects a
  visible group (`:114,122`). Gate lives in `game.js` only; do **not** set
  `group.visible=false` inside `createEntrance` or the test page goes
  blank. Subgroup variant (§4.1) must likewise default the subgroup
  visible in `entrance.js` and let `game.js` init hide it.
- **Survival objective step 1** ("Pass the Rogersville town sign",
  `(1536,-2430) r16`, `:6854-6857`): survival-only objective, gate ON in
  survival — unaffected. In skate the objective doesn't run.

## 3. Traffic threading after the gate + ped residual (derived, not runtime-measured)

Geometry (computed from `entrance.js:198,207-230`): slot y −2417.7…−2417.2
(0.5 m); centreline y −2417.5 sits 0.3 m from jersey-3's south face, 0.2 m
from the car's north face. Traffic body half-width ≥1.0 m (player-car
`VEH.w` 2.02 `:205` as proxy; traffic push-box hw 1.35 `:1874` as upper
bound) ⇒ per US-72 x=1540 crossing today, flank overlap ≈0.7–1.05 m into
jersey 3 **and** ≈0.8–1.15 m into the car, centre inside the slot. Clip
window per crossing ≈ (footprint x-extent 0.8/1.9 m + body length
4.9–5.9 m) ÷ cruise 7–12 m/s ≈ **0.5–0.9 s (jersey) / 0.6–1.1 s (car)**,
heading-along-road assumed. Only cars routed on the US-72 edge crossing
x=1540 incur it — not all 12 townwide per pass.

| Mode | Traffic rendered incursion | Player at wall | Ped rendered incursion |
|---|---|---|---|
| Skate **before** | >0 every x=1540 crossing (above) | Collides + bails (`:6360-6371`) | >0 conditional (§3.2) |
| Skate **after gate** | **0** — meshes hidden, list empty; centres still cross the coordinates over empty road (parametric path unchanged, no push fight `:1847`) | Passes through the line, no hit, no bail — asserted explicitly (§7) | **0 rendered** (invisible line) |
| Survival before/after | 0 = 0 (hidden, not updated `:6483-6487`) | Unchanged | **Unchanged residual** (§3.2) — gate does not fix peds |

### 3.2 Ped residual (the one actor the gate does not fix)

Peds run in all modes (`:6488`); offsets ±3.2 m from centreline −2417.5
land at y ≈ **−2414.3** (jersey 3 spans −2417.2…−2414.2 ⇒ 0.1 m inside its
north face) and y ≈ **−2420.7** (car spans −2422.3…−2417.7 ⇒ mid-body),
at x=1540, for the ped whose fixed `side` (`:2009`) and current US-72 path
align — reached via init (`:2018,2021`) or relocate (`:1964-1980`, born
200–400 m ahead, no clearance check). Centre-in-footprint dwell at
1.4 m/s crossing perpendicular: jersey x-extent 0.8 m ≈ **0.57 s**, car
1.9 m ≈ **1.36 s** (longer on diagonal road heading); the <2.5 m player
freeze (`:2038`, gait frozen too) can park a ped inside a footprint
indefinitely while the player stands near the wall. In skate this is now
invisible (empty road); in survival the meshes are back and the clip is
real. Fix belongs to the ped-masking slice (trafcollide S/L pattern:
mask/freeze ped segments crossing the band in survival), **not** bundled
into M unless the boss explicitly pulls it forward (§4, subordinate call).

## 4. Boss-call options table (pending — defaults recommended, none applied)

### 4.1 Whole-group vs subgroup gate

| Option | Diff | Skate/title look | Cost/risk |
|---|---|---|---|
| **A. Whole group** (default spec §2) | `game.js` only (~10 lines) | Entrance gone in skate **and on the title screen** (§1.3.5): no sign, no quarantine/bridge boards | Smallest diff; loses the title-backdrop set piece; town-limit sign absent from timed runs |
| **B. Subgroup** (recommended if sign/title matters) | + `entrance.js`: collect concrete/burnt/steel/rust meshes (`:209-230` batches already barricade-only) into `barricadeGroup`, return it alongside `group`; helper toggles `e.barricade.visible`, colliders identical | Sign + quarantine + bridge boards always visible; only jerseys/car/trim vanish in skate | ~15 extra lines; `drawCalls` accounting (`:286`) and `entrance_test.html:115` must count subgroup children or the test under-reports |

### 4.2 Sign visibility in skate (subsumed by 4.1, called separately by brief)

| Option | Consequence |
|---|---|
| Sign (posts+board) always visible | Needs B (or A plus reparenting sign meshes — same work). Posts have no colliders in any mode today, so no invisible-wall is created; player already walks through sign posts in survival |
| Sign survival-only | A as-is. Note objective step 1 is survival-only (`:6855`), so no gameplay loss — only fiction/title loss |
| Sign always, quarantine/bridge survival-only (**not recommended**) | Board planes are separate meshes (`:242,259`) but their backings/posts live in the shared wood/green batches (`:247-249,264-266`) — hiding planes alone leaves blank backing boards standing. Needs per-sign batch split in `entrance.js`; price as its own slice |

### 4.3 The 0.5 m slot: close vs widen vs leave

| Option | Data change (`entrance.js`) | Effect |
|---|---|---|
| **Close** (recommended; hollowextra §7 default) | Mesh **and** collider together, e.g. jersey-3 hy 1.5→2.0 (south face −2417.7, touching car north face) with concrete box sz 3.0→4.0 (`:209-212`) — collider-only extension would create a 0.5 m invisible lip | Continuous wall in survival; pin-pocket grind gone; skate unaffected (gated off); south skate gap becomes the sole route |
| **Widen** to a deliberate second gap | Gap >0.9 m passes Hollow (Ø0.9), practically ≥1.2–1.4 m with radius margin; ≥2.2 m would pass traffic-width bodies. Current 0.5 m passes **nothing** (skate Ø0.6 > 0.5) | Mid-road breach in the survival wall; only sane if design wants a second chokepoint — then Hollow gap-steering (hollowextra L) must price it |
| **Leave 0.5 m** | None | Survival pin-pocket at the slot mouth remains (hollowextra §3.2 accepted-behaviour note). Must be a decision, not an accident of centreline placement |

Subordinate (not a boss call in the brief, flagged so it isn't lost):
survival ped masking (§3.2) — bundle into M only on explicit boss pull;
default L.

## 5. Top risks

1. **XOR divergence at a future edit.** A second writer to
   `group.visible` or `extraColliders` (e.g. a debug toggle, a finish-path
   "cleanup") silently recreates invisible/ghost walls. Mitigated by the
   single helper; §7 proof greps for exactly two write sites.
2. **Restart duplication if the clear is dropped.** Push-without-clear on
   `R`/again restarts doubles pushes (§2.1) — reads as "wall yeets the
   player east". The `length = 0` line is load-bearing; proof §7.3 counts
   it.
3. **Title-screen regression (whole-group A).** Fresh load shows empty
   US-72 behind the title (§1.3.5). If the boss scores captures there,
   this fails review despite passing every counter — hence B recommended
   when in doubt.
4. **Geometry-only probes false-fail skate.** Traffic/ped centres still
   cross footprint coordinates in skate. Any incursion counter not ANDed
   with `group.visible` reports phantom failures and invites a bogus
   "fix" (e.g. masking the US-72 traffic edge, which would empty the
   opening view). §7 defines the rendered form.
5. **Survival ped clip survives and gets blamed on the gate.** §3.2 is
   pre-existing and unchanged; if M ships without ped masking, release
   notes must say so, and §7 counts peds separately so the residual is
   visible, not laundered into a pass.
6. **Subgroup accounting drift (option B).** `drawCalls =
   group.children.length` (`entrance.js:286`) no longer describes the
   gated set once a subgroup exists; `entrance_test.html:160-167` and any
   perf budgets reading it under-count until updated in the same patch.

## 6. Slice order

1. **M — this gate** (§2; variant per boss calls §4.1/4.2). One patch,
   `game.js` (+ `entrance.js` only if B). Passes §7.1–7.3, 7.5.
2. **Slot data decision** (§4.3) — bundled with M if "close", its own
   one-line-data patch in `entrance.js:209-212/:230` otherwise (mesh+
   collider together). Boss call, not patcher discretion.
3. **Hollowextra S1+S2** (separate spec): chase/spawn `pushOutExtra`.
   Lands after M so Hollow never wires into skate colliders. Passes its
   P1–P3 against the gated survival state.
4. **L — survival ped masking** (§3.2) and Hollow gap steering
   (hollowextra L). Independent lanes; neither blocks M.

## 7. Proof bar (binding; counters via existing `window.__rsw` exposure)

Static predictions today: §7.1/7.2 FAIL by construction (always-on);
§7.3 n/a (no toggle). All runtime numbers below are assertions to run,
not results — this lane ran no browser.

1. **Gate state machine.** Fresh load (title): `survival.entrance.group
   .visible === false` (whole) / `barricade.visible === false` (subgroup)
   **and** `pushOutExtra(1540,-2412.6,0.45)[2] === false` at jersey centre
   and `(1540,-2420)` at car centre (probe exposed `:2420`; survival
   object `:6909`). After survive-btn (`:4065`): both flip true/live.
   After quit-btn (`:4072`): both false/empty. After play/free
   (`:4066-4067`) from over (`:4071`): false/empty. **minPair-style XOR
   assert every transition: `visible === (pushOutExtra hit at either
   centre)`** (subgroup: `barricade.visible === hit`).
2. **Traffic/ped/player behaviour.** Scripted US-72 x=1540 crossings,
   skate: ≥20 traffic crossings — rendered incursion (§Glossary) = **0**;
   player drives/skates the full barricade line at roadY −2417.5 — no
   bail, no `hitAny` slow (`:6368` path never taken). Survival: player
   head-on jersey/car outcomes identical to pre-change (bail/halve);
   traffic hidden (`:6484`); peds counted separately — survival rendered
   ped incursion reported as-is (expected >0 possible, §3.2), skate
   ped rendered incursion = 0.
3. **Restart idempotency.** survive → `R` ×3 (`:4006`) → again (`:4070`):
   push-out delta at a jersey face equals the single-collider value every
   time (no duplication growth, §5.2); gate state matches mode after
   each. `finishSurvival`/`finishSurvivalDeath` paths: gate state inert
   in `over` (whatever survival left it), re-synced on next `startRun`
   either direction — assert no crash and correct post-restart state.
4. **Static write-site audit.** Grep `extraColliders` + `entrance.group
   .visible` (or subgroup) in `web/`: writers = helper + init-default
   only; `quitToTitle`/`finishSurvival*` contain no writes (§1.3.3–4);
   hide-loop name exclusion (`:6976`) intact.
5. **No-regression.** Survival entrance draw calls unchanged vs
   `entrance_test.html:115` baseline; `entrance_test.html` still renders
   the full set piece with `colliders.length === 4` (`:163-167`);
   survival spawn reached (`:6984-6989` coordinates) and objective step 1
   completes at the sign (`:6855-6857`); Hollow cap/speed/spawn unchanged
   (hollowextra P6 owns those counters once S1 lands).
6. **Acceptance view.** Desktop counters are supporting; phone spot-check
   (title → free skate → survive, crossing x=1540 each way) is acceptance
   per repo rules. Before/after screenshots at the entrance in both modes
   attached to the patch report.

---
Skipped: no browser/device run (lane), so §3 traffic/ped numbers are
derived from `entrance.js` geometry + `game.js` actor constants at
`93fc92e`, not observed; traffic GLB true widths not in code (proxy range
used, §3); US-72 road width at the south skate gap not measured from
`town.json` (slot-close arithmetic uses collider faces only); sign-post
walk-through noted pre-existing, not counted. Unresolved boss calls:
whole-group vs subgroup (§4.1), sign in skate/title (§4.2), slot
close/widen/leave (§4.3), ped masking in M vs L (§3.2 subordinate). Risk:
all anchors rot with `game.js` churn — re-grep by symbol at apply time.
