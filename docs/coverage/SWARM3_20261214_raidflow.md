# SWARM3 2026-12-14 — Raid-night flow UX audit (dusk → dawn)

Scope, cloud/light only: targeted read of raid/dawn presentation and agency in
`web/game.js` (raid resolver/telegraphs L4692–4942, build/repair/gate
L4480–4686 + L5036–5184, start/death/dawn L5864–5952, L6056–6129,
cycle L6415–6463, timed branch L6156–6171), `web/survival_hud.js` (full),
`web/base.js` damage rendering (L306–333). Pressure-curve/spawn-director
findings are owned by `SWARM3_20261214_nightloop.md` and not re-litigated
here except where they collide in the flow. No browser/phone run; no code
edited. Game code as supplied at HEAD `85415a4` (working tree also carries
the later critic-checkpoint docs commit; web code above read as-is).

## Verdict

**The raid night is a readable three-beat script with no playable middle —
CONDITIONAL.** The bookends are genuinely good: two actionable telegraphs
(Golden count/strength, Dusk perimeter-hp checklist, `game.js:4915–4941`),
a deterministic damage table whose every line carries hp-after *and* repair
cost (`:4900–4904`), and a persisted dawn report shown once at the next dawn
(`:6444–6451`, reload path `:5938–5944`). But between dusk and dawn the
player has almost no flow to inhabit: the raid resolves in one batch frame
at p=0.8 (`:6457–6460`) with the result shouted through three stacked text
channels for 6 s and then gone; the objective line keeps displaying the
pre-raid "Repair now" warning for the rest of the night (`raidObjectiveHold`
is never cleared by resolution, only at dawn `:6437`); the only verbs that
matter (repair, close the gate) exist solely inside build mode, which
freezes the clock, telegraphs, raid, and swarm outright (`:6419–6462`) —
so preparing for the raid means pausing it; and the dawn report is consumed
from the store at the moment it *starts* displaying for a fixed 6 s
(`:5940–5943`, `:6448–6450`), whether or not anyone read it. In free skate
the base can be built but never raided, and in timed runs the raid branch
is unreachable — the same base has three different consequences depending
on mode, none of them explained in-game.

## Glossary (6)

1. **Telegraph hold** — the dusk warning text parked in the HUD objective
   slot (`raidObjectiveHold`, `game.js:4707`) and re-asserted every 200 ms
   by `updateSurvivalHud` (`:5557`). Intended as persistence; currently
   outlives the event it warns about.
2. **Abstract resolver** — `resolveRaidNight()` (`:4862`): no raider actors;
   a table lookup (`RAID_DMG`, `:4709`) applied in one batched
   `applyBaseDamage` round-trip (`:4895`). Location, sightlines, and the
   player's position do not exist for it.
3. **Decision window** — p 0.75→0.8 between the dusk telegraph and
   resolution. On the canonical Day-4 raid night that is **10.5 s** of
   real time to travel home, open build mode, select pieces, and repair.
4. **Build-mode freeze** — entering build mode wraps the entire survival
   cycle block (`:6420`), so clock, `raidTelegraphTick`, raid resolution,
   sky, and swarm all stop while the palette is open.
5. **Palette-only repair** — `repairSelectedPiece()` (`:4653`) is reachable
   only from the build palette's Repair button (`:5048–5054`) after
   tapping a piece inside build mode; there is no in-world prompt
   (`hud.prompt` is used only by loot, `game.js:6871`).
6. **Consumed-once dawn report** — `rsw.survival.v1.lastReport`
   (`:4256–4333`): written by the resolver (`:4907`), shown at the next
   dawn, then cleared — currently cleared *before* the 6 s intro finishes
   rendering rather than after it is read.

## Minute-keyed flow map (canonical raid night = Day 4, 210 s day, `dayLengthFor` `:101–105`)

Assumes survival mode, player outside build mode. Day 1 (240 s) and Day 5+
(120 s) scale proportionally; the decision window shrinks to 12 s / 6 s.

| Elapsed | p / clock | Flow beat | Presentation | Agency |
|---|---|---|---|---|
| 0:00 | 0 / 06:00 | Dawn. Day counter, loot refill state applied. If a past report is stored it is consumed here on (re)start (`:5917–5944`). | HUD intro 5–6 s, `pointer-events:none` (`survival_hud.js:34–40`), no dismiss. | Full: scavenge/build. No hint that tonight is a raid night unless day≡4 mod 3 (`:4722–4724`) — nothing on non-raid days counts down to the next one. |
| 0:00–1:45 | 0–0.5 / →18:00 | Free prep. Build allowed only inside the active site polygon (`:5139–5145`). | Objective = scavenging step text (`:5554–5559`). | Build/repair/gate all available — but opening build mode freezes the clock, so prep time is effectively free (`:6420`). |
| 1:45 | 0.5 / 18:00 | **Golden telegraph** (`:4917–4924`): "Tonight: S raiders, strength 30·S. Repair or run." | Raid banner (top 210 px, 4.5 s) **and** the global `#toast` simultaneously (`raidSay` `:4746–4752`), plus objective hold. No sound. | "Repair or run" — but S and 30·S map to nothing visible: no forecast hp loss, no repair-cost total, no comparison vs gate hp 120. Player must mentally run the table at `:4871–4893`. |
| 1:45–2:37 | 0.5–0.75 | Prep continues, clock running only outside build mode. | Objective hold masks the scavenging step (`:5557` precedence). | Repair/gate only via build mode ⇒ only by freezing the countdown (see Gap 2). |
| 2:37 | 0.75 / 21:00 | **Dusk telegraph** (`:4925–4941`): damaged perimeter hp list, or gate open/closed status. | Banner 4.5 s + toast duplicate + objective hold, 2-line clamped (`survival_hud.js:94`). Long perimeter lists truncate behind the clamp. | Decision window opens: **10.5 s** (Day 4) to get home and repair. Gate-closed text even reads "gate closed? Repair or run." (`:4934`) — the `?` undercuts the one reassurance the player needs. |
| 2:48 | 0.8 / ~21:48 | ⚡ **Resolution frame.** `resolveRaidNight('nightfall')` (`:6457–6460`) runs immediately before `swarm.update` (`:6462`). Damage allocation is position-blind: closed gate absorbs, else first fence + interior shares × perimeter factor, steal if stash exists (`:4867–4894`). | Banner: `"Night raid! "` + *all* result lines joined into one string, 6 s (`:4909–4910`), duplicated onto `#toast`; same frame Hollow toast "Night — the Hollow are coming." (`:6780`) fires on the survival-HUD toast. Four text surfaces at once. | None during the event. Player location is irrelevant to the base's fate; the fightable threat (Hollow, around the *player*) and the un-fightable one (raid, at the *base*) arrive together with no priority cue. |
| 2:48–3:30 | 0.8–1.0 | Night proper. Hollow pressure (nightloop lane). Raid already fully resolved; nothing further happens to the base. | Banner/toast expire after 6 s. **Objective still shows the stale dusk hold** ("Repair now") instead of raid outcome or Hollow count — `raidObjectiveHold` is cleared only at dawn (`:6437`). Partially damaged pieces look identical to intact ones (only hp≤0 squashes to rubble, `base.js:310–333`). | Post-raid repair requires entering build mode (freezes clock/swarm — safe, but reads as an exploit; nightloop Gap 4). No "base hit at X" marker when the player is across town. |
| 3:30 | 1.0→0 | **Dawn** (`:6426–6452`): day++, loot refill, flags/hold cleared, `DAWN REPORT` intro with stored lines for 6 s, "Dawn — day N." toast on top of it. | Lines = per-piece `-N hp (a/b) [DESTROYED] · repair cost` + stolen (`:4900–4904`). Store cleared immediately after intro starts (`:6448–6450`). | None needed — but if the player looked away, the report is unrecoverable; there is no log anywhere else. |

**Death branch:** dying at p≥0.75 on a raid night resolves the raid first
(`:6103–6106`), but the over screen shows only "The raid came anyway."
(`:6119–6121`) — no lines. The stored death report is explicitly *not* due
on same-day re-enter (`:5918–5919`), so the re-entry intro shows "THE QUIET"
(`:5944–5950`) over a base that was just raided; the report surfaces a full
day later. Dying before p0.75 silently postpones the raid to that night's
0.8 (`:6092–6094` comment) with no UI saying so.

**Mode matrix (the same base, three consequences):**

| Mode | Build | Telegraph | Raid resolves | Dawn report |
|---|---|---|---|---|
| Survival (untimed) | At active site only (`:5143`) | Yes (`:4916`) | Yes, p0.8 (`:6457`) | Yes, consumed-once |
| Free skate | Anywhere (`!state.timed`, `:5143`) | **No** — gated on `state.survival` | **Never** — no cycle runs; `T` time-cycling is allowed (`:3994`) but changes nothing for the base | No |
| Timed 2-min run | **No** ("free-skate only", `:5145`) | No | Dead branch: `state.survival && state.timed` is impossible since survival forces `timed=false` (`:5804`, branch `:6164–6167`) | No |

## Top 5 flow gaps

1. **Stale objective hold + triple-channel collision at resolution.**
   `resolveRaidNight` never touches `raidObjectiveHold`; until dawn the
   objective slot keeps preaching the dusk warning ("…Repair now.") over
   the Hollow count and the scavenging step (`:5557`, cleared only
   `:6437`). At the resolution frame the player gets the raid banner
   (top:210px, `:4739–4743`), the identical text on `#toast` (`:4752`),
   the objective hold above both, and the Hollow toast at 30% height
   (`:6780`) — four competing texts, then all raid information expires
   after 6 s (`:4910`). The night's objective should flip to an outcome
   line ("Raid: gate −45 · Hollow: N") at resolution; it flips to nothing.
2. **All defensive agency lives inside the time-freezing build mode.**
   Repair (`:4653–4686`) and gate toggle (`:4623–4633`, palette `:5093`)
   require build mode + piece selection; nothing in the world prompts
   repair on a damaged piece (`hud.prompt` is loot-only, `:6871`). But
   build mode skips the whole cycle block (`:6420–6463`): telegraphs,
   resolution, sky, and swarm freeze. So the intended verb loop —
   "see damage → go repair it before dark" — can only be executed by
   stopping the very countdown it races. Worse, the gate the player
   closes for the *abstract* table does not stop the *physical* Hollow,
   whose collision is town-building `pushOut` only (`:6809`) — the
   presentation (closed orange gate panel, `:4600–4607`) promises a
   barrier the night does not honour.
3. **Dawn report is ephemeral and consumed before it is read.**
   Fixed 6 s regardless of line count (up to ~8 long lines, `:5943`,
   `:6446`; timers `survival_hud.js:441–447`), root is
   `pointer-events:none` (`survival_hud.js:34–36`) so it cannot be
   dismissed, extended, or scrolled, the game keeps running behind it,
   and the store is cleared in the same tick the intro fires
   (`:6448–6450`; restart path `:5938–5943`) — a phone lock, a glance
   away, or a reload mid-intro permanently deletes the only record.
   The death-raid variant is worse: lines are withheld on the over
   screen and on same-day re-enter (`:5918–5920`, `:6119–6121`), then
   delivered a day late under the wrong dawn's title.
4. **Telegraph numbers don't translate into decisions.** Golden gives
   "S raiders, strength 30·S" (`:4920`) — units that never reappear;
   the damage table, repair costs, and the closed-gate-absorbs-everything
   rule (`:4871–4893`) are all computable from live state but never
   forecast. Dusk lists damaged perimeter hp (`:4931–4932`) into a
   2-line-clamped, 68 vw objective (`survival_hud.js:86–94`) with a
   4.5 s banner — three damaged fences already overflow. Non-raid days
   give no "next raid: Day N" countdown anywhere, so the first raid
   night (Day 4) is also the first time the mechanic is explained.
5. **No agency *during* the raid night, and no spatial link to the base.**
   Resolution is one batch (`:4895`) picking `firstOf(type)` by list
   order (`:4866`, `:4884–4892`) — not nearest, not breached-side, not
   where the player stands. There is no defend/interrupt window between
   dusk and resolution beyond the 6–12 s decision window, no attack
   marker while away (Hollow spawn around the *player*, `:6766–6769`,
   while the damage lands on an unseen base), and "run" in the telegraph
   text names no destination. After 0.8 the base is inert until dawn;
   before 0.75 death silently reschedules it. In free skate and timed
   runs the entire flow simply does not exist (mode matrix above) with
   no in-game word about that either.

## Slices (presentation/agency only — reuse banner, HUD, palette, store)

### S — small (hours, no new assets)

- **S1 Flip the hold at resolution.** In `resolveRaidNight`, replace
  `raidObjectiveHold` with an outcome summary built from the lines it
  already generates ("Raid hit: 3 pieces · gate destroyed"), so
  `updateSurvivalHud` shows results, not the stale warning, all night.
  One assignment next to `:4906`.
- **S2 One channel, scaled dwell.** Drop the duplicate global `toast()`
  in `raidSay` (`:4752`) or keep banner-only for raid lines; scale banner
  seconds by line count (e.g. `3 + 1.2 × lines`, cap ~12) instead of the
  fixed 6 s (`:4910`). Same fix for telegraphs.
- **S3 Read-then-consume dawn report.** Clear `lastReport` in the intro's
  completion callback, not at fire time (`:5940`, `:6449`); scale intro
  seconds by lines (2.5 s + 1.2 s/line) via the existing `seconds`
  parameter (`survival_hud.js:441`). Optionally a pending-report dot on
  the clock panel until read.
- **S4 Telegraph translation.** Golden line appends the forecast from the
  existing allocation rules run read-only against live pieces: closed
  gate → "gate −45S/3, interior safe"; open → worst interior list with
  repair-cost total. Add "next raid Day N" to the clock/day line on
  non-raid days (`isRaidNight` arithmetic already exists, `:4724`).
- **S5 Dusk list fits.** Raise the objective clamp for the hold text only
  (e.g. a `sh-long` class, 4 lines, phone width) or summarise as
  "3 pieces damaged · worst: fence 12/120 — open build to repair".
  Fixes the `:4934` "closed?" wording while there.

### M — medium (days; two need a boss decision)

- **M1 In-world night repair prompt (decision: does repair stay
  build-gated?).** When the player nears a piece with hp < max, fire
  `hud.prompt` ("E · Repair fence — 3 wood") wired to the same
  `repairSelectedPiece` core refactored to take an index; at night this
  is the player-facing verb the telegraphs already promise. Decision:
  allow it outside build mode at a time cost (channel/repair timer) vs.
  keep build-only and accept the freeze exploit below.
- **M2 Resolve the build-freeze contradiction at night (decision).**
  Options: (a) clock/swarm keep running in build mode after p0.75
  (entering build at night is exposure, not pause); (b) build mode at
  night allowed but raid resolution no longer deferred by it — resolve
  on schedule against the layout as frozen at entry. Either kills the
  stall; (a) is one gate change at `:6420`, (b) needs the resolver
  hoisted out of the `!buildMode` block.
- **M3 Stagger raid vs Hollow presentation.** Hollow activates at 0.8;
  move raid resolution display to 0.85–0.9 (allocation unchanged) with
  the objective showing both lines ("Hollow: N · raid strikes at dark")
  — needs the two-line objective from S5. Unifies the timed branch's
  nightfall rule (`:6166`) as a comment-level cleanup while in there.
- **M4 Damaged-piece world readout.** Tint/squash partial damage in
  `base.js` rebuild (second squash tier or darker material swap for
  hp<max, reusing the rubble merged-set path `:310–333`) plus a dawn
  "Repair all affordable" action in the palette listing damaged pieces
  sorted by hp — reuses `repairCostOf`/`canAfford` (`:4648–4661`).

### L — large (only if the raid becomes a pillar)

- **L1 Defendable raid window.** Raiders as actors calling the existing
  `applyDamage` contract (`:4813–4818`) in waves between 0.8 and dawn,
  with an attack marker on the HUD edge toward the base — player
  position and gate state become real variables instead of inputs to a
  batch formula.
- **L2 Persistent dawn log.** A readable report screen (pause-menu tab)
  retaining the last N nights' lines from the store instead of
  consumed-once; death reports shown on the over screen immediately.
- **L3 Free/timed mode parity.** Either raiding is survival-only by
  design (say so on the build palette in free skate: "Raids only in
  survival") or free skate gains an opt-in raid toggle reusing the same
  telegraph/resolver. The current silent absence is the worst option.

## Phone proof steps (acceptance on device, portrait Safari, real thumb)

Supporting probes exist today: `__rsw.forceRaidNight`,
`__rsw.survivalDay` setter, `__rsw.runRaidNow()`, `__rsw.lastRaidReport()`,
`__rsw.raidBanner()` (`:5240–5251`). Before any fix: seed Day 4
(`survivalDay=4`), a base with one closed gate, one fence at ~40 hp, a
stash and campfire, wallet ≥ repair costs.

1. **Telegraph comprehension:** play to Golden (1:45) one-handed; without
   pausing, player states expected hp loss and total repair cost. FAIL
   today: only "strength 90" is given. Repeat at Dusk with 3+ damaged
   perimeter pieces: count visible list items before clamp/banner expiry.
2. **Decision-window race:** at Dusk, travel home and repair the fence.
   Record whether it is completable inside 10.5 s with touch selection in
   build mode; note the clock freezing on entry (build-freeze check:
   enter build at 2:40, wait 20 real seconds, exit — confirm day01
   unmoved and raid unresolved).
3. **Resolution frame capture:** at 2:48, screenshot/record: count
   simultaneous text surfaces (banner, `#toast`, objective, Hollow
   toast), read the full raid line-set aloud before it expires, then at
   +15 s read the objective line (expect stale "Repair now") and check
   whether the gate's hp can be determined from the world without
   opening build mode/per-piece taps (expect: no — partial damage is
   invisible, `base.js:310`).
4. **Away-from-base raid:** start the same night across town scavenging;
   verify no marker/moment tells the player *where* damage landed or
   that it happened, beyond the 6 s banner.
5. **Dawn report retention:** survive to dawn; at intro onset, lock the
   phone / reload the page mid-report, re-enter survival; FAIL today if
   the report is gone (consumed at fire time) — after S3 it must re-show
   once. Count seconds the full line-set is on screen vs. lines present.
6. **Death path:** die at p≈0.8 on the raid night; over screen must (post
   S3/L2) show the raid lines, not only "raid came anyway"; re-enter
   same day and confirm the intro does not claim "the quiet" over a
   raided base.
7. **Mode parity check:** in free skate, build the same base, cycle `T`
   to nightfall and across a full day boundary — confirm no telegraph,
   no resolution, no report (documents L3 as-is). In a timed run,
   confirm build button denial copy and absence of any raid text.
8. **Repair verb audit (post-M1):** after a raid, stand by a damaged
   piece *outside* build mode; repair prompt must appear from
   `hud.prompt`, cost must match the dawn report line, wallet deduction
   must match after a reload. ≥44 px targets, one-handed, no hover.

*Skipped/not checked (light pass): no night was played on device; all
timings computed from `dayLengthFor`/p-thresholds in code; `firstOf`
list-order effects, Hollow-vs-gate collision, and the timed-branch
resolution were read, not reproduced. Risk: S4's forecast numbers in
this doc use S=3 (Day 4); the allocation's overflow/steal edge cases
should be re-derived from `resolveRaidNight` before implementation, not
trusted from the summary here.*
