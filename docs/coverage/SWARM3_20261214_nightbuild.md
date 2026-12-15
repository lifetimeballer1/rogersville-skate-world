# SWARM3 2026-12-14 — Night build-freeze rule design (decision spec)

Scope: junction `rogersville-world` only, HEAD `93fc92e` (verified
`git rev-parse --short HEAD` = `93fc92e`; `web/game.js` + `web/base.js` targeted
reads). Cloud/light: no browser, no code edits. Inputs:
`SWARM3_20261214_hollowdmg.md` (build-freeze must close in the same slice as
Hollow chew, §4 risk 4 / §5 S2), `SWARM3_20261214_repairflow.md` (dawn repair
panel spec; `:267–269` explicitly leaves freeze closure to this lane),
`SWARM3_20261214_nightloop.md` (Gap 4 / M4), `SWARM3_20261214_raidflow.md` M2.

## Verdict

**DECISION READY — ship Option A-strict with Hollow chew; do not ship naive
refusal alone.** Today entering build mode at the active site stops the whole
night (`game.js:6430` gate, §2 below), so "open palette at p=0.79, night never
comes" is a live dominant strategy that makes chew balance unmeasurable
(hollowdmg §4.4). A refusal-only rule (hollowdmg S2 as written: refuse entry
at p≥0.75) does **not** close it — entry at p=0.749 freezes forever. The
minimum complete close is **refuse entry at/after the close threshold AND
force-exit build mode if the threshold crosses while building** (reusing
`exitBuildMode()` :5160–5169, never a bare flag flip). Emergency-repair-only
(Option C, channelled) is the M follow-up if no-repair nights playtest badly;
clock-runs-in-build (Option B) is an L rebalance, not a chew companion.

One deliberate deviation from hollowdmg S2: close at **p=0.8**
(`SWARM_NIGHT_AT`, existing constant :106) not p=0.75. p=0.75 is already the
dusk-warning boundary (telegraph :4927–4943, "Repair now") and on Day 5+
(120 s days, :101–105) the 0.75→0.8 window is only **6 s** — closing at 0.75
deletes the telegraph's own last-chance window. Warning at 0.75, close at
0.8: one existing constant, no new magic number. Boss may overrule to 0.75
for calmer nights; the scoring below is unchanged either way.

## Glossary (6)

1. **Build-freeze** — today's cycle stop while build mode is open
   (`game.js:6430` wraps `:6434–6472`): clock, dawn wrap, telegraphs, raid
   resolution, night lighting and swarm all stop together.
2. **Dusk close** — the rule that full build mode ends for the night at
   `SWARM_NIGHT_AT` (p=0.8): entry refused at/after it, auto-exit on
   crossing it. The subject of this spec.
3. **Last-chance window** — p=0.75→0.8 (12 s Day 1, 10.5 s Days 2–4, 6 s
   Day 5+): dusk telegraph has fired, full building still legal, raid and
   Hollow have not started. Ends exactly at the dusk close.
4. **Pause-clock abuse** — entering build mode before the threshold and
   staying in it to indefinitely defer nightfall, raid resolution, Hollow
   spawn and dawn (loot refill, day counter) at zero risk.
5. **Emergency repair** — a night repair verb narrower than the palette:
   repair of existing damaged pieces only, no place/remove/rotate/gate/site
   actions, clock running (Option C; channelled form is the M slice).
6. **Dawn repair panel** — repairflow's clock-running, at-site panel
   (auto-open once at dawn, `Later` + badge thereafter; repairflow §Flow).
   It must never call `enterBuildMode()` — it is the post-night repair verb
   that makes the dusk close safe, not a freeze backdoor.

## Current freeze audit (HEAD `93fc92e`, verified)

| Surface | file:line | Finding |
|---|---|---|
| Freeze gate | `game.js:6429–6473` | `if (!buildMode)` (:6430, comment :6429 "pauses the sandbox clock and the swarm") wraps: cycle advance on wall-clock `clockDt` (:6433–6434), dawn wrap + day++ + loot refill + report intro (:6436–6463), `night.setProgress` lighting (:6465), `raidTelegraphTick` (:6466), raid auto-resolve at p≥0.8 (:6467–6470), `night.update` (:6471), `swarm.update` (:6472). Inside the palette the night literally cannot arrive, deepen, or end. |
| Not frozen | `game.js:6426–6428, 6483–6488, 6925` | Asymmetry: `loot.update`, `syncHaulToInventory`, `objectives.update` (:6426–6428) run *before* the gate, i.e. during build freeze; pedestrians/traffic visuals (:6488) and — only in build mode — `base.update(dt)` (:6925) also run. Freeze is a night-systems freeze, not a sim freeze. Player is stationary and input-zeroed (:5153–5154), so the live loot/objective ticks have little to act on, but the seam matters for Option B (see §3). |
| Entry | `game.js:5142–5159` | `enterBuildMode()`: no cycle/night check at all. Survival gate is site-only (`survivalBuildHere` :5141, `playerInActiveSite` :5137–5140; refusal copy :5147). **Order wart:** `if (paused) resumeGame()` (:5144) runs *before* the buildable check (:5146), so a night refusal added naively at :5146 would unpause the game and then refuse — night-close check must run before resume, or the pause-menu button must be hidden (§4 copy). |
| Entry affordances | `game.js:5128–5134, 5171, 5175–5186` | Pause-menu `Build base` button (:5128–5130) and HUD build button both call `toggleBuildMode()` (:5170–5171). Visibility `refreshBuildBtn()` (:5175–5186) checks mode/timed/photo/at-site only — no night state. A dusk-close rule must cover both buttons plus the probe `__rsw.toggleBuild` (:5234). |
| Exit | `game.js:5160–5169` | `exitBuildMode()` does real work: flag, body class, `zeroInput()`, `base.exit()`, `archiveActiveSite()`, `rebuildBaseColliders()`, palette hide. Auto-exit at crossing must call this verbatim so site archive + colliders stay correct; flipping `buildMode` alone would strand an unarchived layout and stale colliders. |
| Palette verbs in freeze | `game.js:5041–5097, 5098–5126` | While frozen the player can place (ghost grid :5059–5079, `basePlaceAt` :4396), `repairSelectedPiece()` (:5055 → :4655–4688: instant full-hp restore, flat `ceil(C/2)` :4650–4654, save-verify-then-charge :4670–4679), remove/rotate/gate-toggle (:5093–5095), and switch site (:5045). Every spend/save in the game is available with the night paused. |
| Swarm timing | `game.js:106, 6467, 6781–6794, 6828` | `SWARM_NIGHT_AT = 0.8` (:106). Swarm activates only via `swarm.update` inside the gate; it self-clears below 0.8 (:6782–6786), spawns 24–38 m ring, trickle 4.5 s, cap `min(18, 3+2·day)` (:6792–6794), hits player at contact (:6828). Freeze before 0.8 ⇒ no Hollow ever; freeze after 0.8 ⇒ existing Hollow frozen mid-chase until exit. |
| Telegraphs | `game.js:4917–4944` | Golden warning p≥0.5 (:4919), dusk warning p≥0.75 (:4927) with damaged-perimeter readout and "Repair now" (:4934) — **raid nights only** (`isRaidNight()` guard :4918). On non-raid nights there is currently no 0.75 warning at all (nightloop S1 proposes one; this spec needs it, §4). |
| Day lengths | `game.js:98–106` | 240 s / 210 s / 120 s by tier. Night proper (0.8→1.0) is 48 s / 42 s / 24 s. Freeze abuse therefore also defers the *next* day's loot refill and unlocks (:6442, :6450) indefinitely — pause-clock abuse is an economy stall, not only a combat dodge. |
| Scope | `game.js:6425, 5145` | Gate lives inside `state.survival` only. Free-skate build (anywhere, :5145) has no cycle to freeze and is out of scope; timed mode already refuses build (:5146). The dusk close is a survival-only rule. |

## Options and exploit scoring

Scores are exploit *resistance* (5 = abuse closed, 1 = abuse wide open).
"Pause abuse" = stall night/dawn indefinitely. "Repair abuse" = reactively
out-heal Hollow chew / raid damage (hollowdmg C1 analysis: instant full
repair per tap vs ~3.33 dps pair chew collapses defense to wallet size).
"Placement abuse" = building new perimeter mid-fight (new fence between
Hollow and player, gate toggling under attack).

| Option | Pause abuse | Repair abuse | Placement abuse | UX / soft-lock risk | Size |
|---|---|---|---|---|---|
| **A1 Refuse entry ≥0.75 (hollowdmg S2 as written)** | **2** — entry at 0.749 still freezes forever; the documented exploit merely moves 0.05 earlier | 3 — no *new* entry repair at night, but the 0.749 entrant repairs free all "night" | 3 — same loophole | Low disruption; but silent-feeling arbitrary cutoff on non-raid nights (no telegraph exists there) | S |
| **A2 Refuse ≥0.8 + auto-exit on crossing (recommended S)** | **5** — no entry path and no dwell path survives the threshold; dawn/raid/spawn all proceed | **4** — night repair impossible; last-chance window permits pre-emptive repair, which is telegraphed and fair | **5** — no building at/after dark at all | Auto-exit mid-ghost is abrupt (mitigated: exit verb archives + rebuilds colliders, copy §4); no soft-lock — next-morning build and dawn panel both repair | S |
| **B Build allowed, clock+raid+swarm run in build** (delete/narrow the :6430 gate) | **5** — nothing to pause | **2** — instant repair (:4667) now usable *during* live Hollow attacks; out-heals capped chew (hollowdmg C1, rejected there for v1) | **2** — place/repair pieces as a shield while Hollow chew; palette aiming on a 48vh phone sheet under attack | Fairest-feeling, hardest to play; player stationary (:5154) while swarm runs ⇒ building at night is close to suicide unless repair stays instant, which is the exploit | M code, **L rebalance** |
| B′ Clock pauses, spawned swarm keeps moving (nightloop M4 variant) | **2** — entering before 0.8 still prevents spawn, raid and dawn forever (the stall); only post-spawn entry is punished | 3 — pre-night freeze-repair unchanged; post-spawn repair under attack | 3 | Two half-frozen states to explain ("clock stopped but they aren't") | S code, poor closure — reject as sole fix |
| **C Emergency repair only at night** (repair-only surface, clock runs; instant form) | **5** — no palette to hide in | **2** — instant full restore on the selected piece is C1 again, clock running or not (`repairSelectedPiece` :4655) | **5** — placement/removal/gate/site all excluded by construction | Needs a selection/repair surface outside build aiming; prompt arbitration swing > loot > repair (repairflow §Flow) | M |
| **C-channel** (C + standing channelled repair, swing interrupts) | **5** | **4** — channel at ~5 hp/s vs 3.33 dps pair chew, costs the swing button, attacker persists while channeling (hollowdmg C2/M1 shape) | **5** | Best long-term night verb; must be priced against faucet + chew jointly | M–L (own slice, repairflow M3/L1) |

Reading: only A2 closes pause abuse at S size. B and C-instant close the
pause but reopen the repair exploit that hollowdmg §3 Option C already
rejected; C-channel is sound but is a designed verb, not a gate tweak, and
must not gate the chew slice.

## Recommendation

**Adopt A2 now, in the same slice as Hollow chew (hollowdmg S3); adopt
C-channel as the M follow-up gated on playtest; defer B until building
under threat is a designed pillar.**

1. **Close threshold = `SWARM_NIGHT_AT` (0.8, :106)** — reuse the constant
   everywhere (entry check, crossing check, button visibility); never
   hardcode a second 0.8. Warning stays at 0.75 (existing telegraph
   boundary).
2. **Entry:** `enterBuildMode()` refuses in survival when `day01 ≥ 0.8`,
   checked *before* the `resumeGame()` at :5144 (fixing the order wart
   noted in §2), with the §4 toast. `refreshBuildBtn()` hides/disables
   both the HUD button and pause-menu button at/after close so the
   affordance never promises what entry will refuse; the probe path
   (`__rsw.toggleBuild` :5234) goes through the same check.
3. **Crossing:** if `buildMode` is open when `day01` reaches 0.8, call
   `exitBuildMode()` once (:5160–5169 verbatim — archive, collider
   rebuild, palette hide) with the §4 toast. Implementation note: the
   crossing check cannot live inside the `!buildMode` block (:6430) —
   it must evaluate `day01` from `survival.cycle` *outside* that gate or
   restructure the gate so cycle advance is computed first and build-mode
   gating applied per-consumer. Order against raid resolution (:6467)
   must be proof-barred: at the crossing frame, exit happens and raid +
   swarm proceed that same frame or the next — never a frame where both
   are skipped.
4. **Daytime freeze stays** under A2 (accepted sandbox-building pause;
   dawn-loot deferral by day-building is bounded because crossing
   force-exits). Removing it is Option B/L, explicitly out of the chew
   slice.
5. **Dawn panel interaction:** the panel (repairflow M2) remains the
   morning repair verb and is unaffected — clock-running by spec, never
   enters build mode (repairflow :76–80). Nightbuild adds one rule:
   the panel's badge may *display* damage at night, but tapping it at
   p≥0.8 must not open a repair surface under A2 (toast §4) — otherwise
   the badge becomes the C-instant backdoor by accident. If/when
   C-channel ships (M), that same tap target becomes the emergency
   repair entry, and the panel-open-across-0.8 regression (repairflow
   proof bar: raid fires on schedule behind the panel) becomes the
   nightbuild regression too.
6. **Sequencing:** A2 ships with chew or not at all (hollowdmg §5 S2/S3
   together). Repairflow S1 (pro-rata costs) should precede or accompany
   so last-chance and dawn repairs are priceable; the dawn panel proper
   (M2) can follow — A2 has no hard soft-lock without it, since
   next-morning build mode (p<0.8) repairs through the existing palette
   verb (:5055).

## UX copy (exact strings proposed)

| Moment | Copy | Where |
|---|---|---|
| Dusk warning, every night (new; raid nights keep :4934 text) | `Hollow at dark — hold or run.` | nightloop S1 telegraph, p≥0.75, all nights |
| Entry refused at/after close | `Night's here — building's done. Repair at dawn.` (2.5 s toast) | `enterBuildMode()` refusal, replaces site-copy branch |
| Auto-exit on crossing | `Dusk — build mode closed. Get inside.` (2.5 s toast) | crossing hook, after `exitBuildMode()` |
| Badge tap at night (A2) | `Repairs run at dawn — survive the night first.` | dawn-panel badge, p≥0.8 (becomes C-channel entry copy in M) |
| Button state at/after close | HUD + pause buttons hidden (`refreshBuildBtn` :5175–5186 gains the close condition); if shown disabled instead, label `Build · dawn` | both affordances, same predicate as entry check — one shared `buildClosedTonight()` predicate, three consumers |

All toasts reuse the existing `toast(text, seconds)` channel (:5147
pattern); no new UI chrome. Refusal must also play the existing error
sound (`sound('build-error')`, :4663 pattern) so a refused tap does not
read as a dead button on touch.

## Top risks

1. **Auto-exit loses in-progress placement.** A ghost armed or a piece
   mid-aim at crossing vanishes with the palette. Mitigation is copy +
   the 0.75 warning (12 s/6 s of notice), not deferral: partial placement
   persistence (keep ghost, reopen at dawn) is new state for no v1 gain.
   Proof bar asserts no piece is placed/charged by the exit itself.
2. **Frame-order at the crossing.** Raid auto-resolve (:6467), swarm
   activation (:6782) and dawn wrap (:6436) all key off the same `day01`
   computed inside the gate A2 restructures. A botched restructure can
   double-fire the raid, skip a frame of swarm spawn, or exit-and-freeze
   (buildMode false but gate still closed on a stale flag). The crossing
   proof (§Proof) is load-bearing, not ceremony.
3. **Short last-chance window on Day 5+.** 6 s between warning and close
   (:101–105 tiers) may read as "the game stole my palette." If playtest
   says so, the fix is moving the *warning* earlier (0.6) or lengthening
   Day 5+ — not reopening night building. Boss decision point, recorded
   here so it is not discovered as a bug.
4. **Pause-menu path.** `resumeGame()` precedes the buildable check
   (:5144); a refusal inserted after it unpauses into a refused build —
   player dropped back into live night believing they opened the
   palette. Check-before-resume or hide `pauseBuildBtn` at close
   (:5178 `pbShow` gains the predicate) — pick one, proof it (§Proof).
5. **Chew + A2 reads as helplessness.** Rubble at 0.8 stays rubble until
   dawn; under chew (hollowdmg S3) Hollow may then walk in. That is the
   intended v1 stakes (hollowdmg C3), but if first-night playtests show
   quit-rate spikes, C-channel (M) is the pre-designed relief valve —
   do not soften A2 ad hoc (e.g. "one free repair") without pricing it,
   or pause/repair abuse creeps back through the exception.
6. **Probe/test surface drift.** Night state is reachable via
   `__rsw` probes (:5243–5254: `forceRaidNight`, `setSurvivalDay`,
   `survivalDay`). Tests must drive `survival.cycle` directly, not the
   probes alone, or they will pass against a state the real loop never
   produces (cf. repairflow's stale-guard warning).

## Slices

### S — ship with Hollow chew (hours)

- **S1 Dusk-close predicate + entry refusal:** shared
  `buildClosedTonight()` (`state.survival && day01 ≥ SWARM_NIGHT_AT`,
  day01 computed as :6464) consulted by `enterBuildMode()` (before
  resume), `refreshBuildBtn()` (both buttons), and the probe toggle.
  Refusal copy + `build-error` sound per §4.
- **S2 Crossing auto-exit:** restructure the :6430 gate so cycle/day01 is
  computed outside the build check; on crossing 0.8 in build mode, call
  `exitBuildMode()` once + toast. Raid/swarm proceed the same frame.
- **S3 Non-raid dusk warning:** p≥0.75 `Hollow at dark — hold or run.`
  on every night (nightloop S1 half), so the close is never unannounced.
- Ship order: S1–S3 **with** hollowdmg S3 (chew core) and repairflow S1
  (pro-rata costs) at minimum; dawn panel M2 may follow.

### M — medium (days; gated on playtest of S)

- **M1 Emergency repair (C-channel):** repair-only night surface —
  nearest-damaged prompt, USE arbitration swing > loot > repair
  (repairflow M3), standing channel interrupted by swing/damage,
  pro-rata per-chunk cost; badge tap at night becomes its entry (§4 copy
  swap). Priced jointly against capped chew (hollowdmg M1) and faucet.
- **M2 Dawn panel** (repairflow M2) if not already shipped: badge tap
  rule flips from "dawn only" toast to C-channel entry at night.

### L — large (only if building-under-threat becomes a pillar)

- **L1 Option B:** clock/raid/swarm run inside full build mode at all
  hours (delete the daytime freeze too); placement-near-Hollow rules,
  palette-under-attack UX on phone, raid-actor parity. Requires its own
  balance pass against C-channel — B and C-channel should not both be
  tuned blind.

## Proof bar

- **Pause-abuse regression (probe):** set cycle p=0.79, enter build
  (legal), advance wall-clock ≥90 s: auto-exit fires at 0.8
  (`buildMode()` probe :5233 false, palette hidden), raid resolves on
  raid nights, swarm spawns, dawn eventually wraps — no stall path
  exists at any entry p ∈ {0.5, 0.75, 0.79, 0.8, 0.9}. Entry attempts at
  p≥0.8 via HUD button, pause button, and `__rsw.toggleBuild` all refuse
  with the exact §4 toast + error sound, and the pause path does **not**
  resume-then-refuse (game stays paused) or the button is hidden —
  one behaviour, asserted.
- **Crossing-frame order:** crossing frame fires exit + raid resolve +
  first swarm spawn exactly once each; no double raid report, no skipped
  spawn, site archived and colliders rebuilt (walk into a placed fence
  after auto-exit: blocked; layout survives reload).
- **Daytime/free-skate regression:** build at p=0.5 freezes the cycle as
  today (A2 scope); free-skate build works at any time; timed still
  refuses (:5146).
- **Dawn panel (with repairflow M2):** panel open across p=0.8 → raid
  fires on schedule behind it, panel re-renders fresh costs, no
  double-charge; badge tap at night shows the §4 dawn-only toast and
  opens nothing; at dawn the same tap repairs rubble (collider returns,
  wallet exact to the pro-rata figure).
- **Phone (portrait Safari, real thumb):** warning → last-chance repair
  → auto-exit at dark with no trapped-in-footprint or stuck-palette
  state, no console errors; buttons ≥44 px throughout; Hollow chew night
  survived behind a closed gate, gate repaired next morning at the
  exact quoted cost.
- **Save stability:** force storage failure on the crossing frame →
  exit still completes (archive failure surfaces via existing
  `noteSaveOutcome`, :4676 pattern), no ghost piece placed, wallet
  unchanged, layout reloads intact.

*Skipped/not checked (light pass): no browser/phone run; hunger/thirst
decay location relative to the gate not audited (needs tick outside
:6425 has no bearing on the close rule); chew DPS and faucet figures are
hollowdmg/repairflow citations, not re-derived. Risk the owner must
know: the 0.75-warning/0.8-close split is this spec's one deviation
from hollowdmg S2's flat 0.75 — if the boss wants the calmer single
threshold, change the constant in S1 and re-run the Day 5+ 6 s-window
playtest before shipping chew against it.*
