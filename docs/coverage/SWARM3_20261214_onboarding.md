# SWARM3 2026-12-14 — Onboarding + objectives flow (title → Day 1 → first scavenge/build/raid)

> Cloud/light audit only: no browser, device, or code edits. Source read via
> junction `midnight-manor/rogersville-world/`: `index.html`,
> `web/objectives.js`, `web/entrance.js`, `web/survival_hud.js`, `web/scavenge.js`
> (targeted), `web/game.js` (title/start/objective/build slices),
> `docs/OBJECTIVES_DAYGATING_SPEC.md`, `docs/coverage/PLAYTHROUGH_QA2.md`.
> Line numbers are junction-accurate as read; re-grep before fixing on live HEAD.
> Given as known-good (per spawning brief): canvas tap places when the ghost is
> aimed at a valid point — QA2 M1 is treated as superseded in part, not closed.

## Verdict: CONCERNS — the first 60 seconds teach; the first reward does not yet

The skeleton is sound and unusually honest: one active objective at a time
(`web/objectives.js:55-91`), a spawn that already faces the road east
(`web/entrance.js:19`, heading `h:1.885` at `web/game.js:6680-6682`), a readable
west-facing town sign ~44 m in (`web/entrance.js:180-181`), banked progress
(`objIndex`, `web/game.js:5881-5886,6881-6882`), and a refusal message that
closes its own loop ("Bicycle unlocks on Day 2 — or reach Town Hall today.",
`web/game.js:3906`; QA2 step 6 vehicle-gate PASS). A new player will understand
*where to ride* by minute 1.

Where they get lost is the second minute onward: the chain's only remaining
instruction is a transient toast, the distance the tracker already computes is
thrown away, the phone verbs (hold **Use**, drag to aim) are never named at
survival start, and the two actions the intro promises — scavenge, then build —
are exactly the two QA2 could not prove by touch (earn UNVERIFIED, canvas-tap
placement FAIL/probe-only: PLAYTHROUGH_QA2.md:110-125,152-165). After Town Hall
the chain simply ends into "Survive the swarm — build and hold"
(`web/game.js:6884,6890`) with no sequenced first-build / first-night lesson.
Fix the S/M slices below (text + existing HUD surfaces, no new assets) and
prove it with one cold first-session phone run before calling Day 1 onboarded.

## Glossary (6)

- **Teachable moment** — a lesson delivered at the exact place/time the player
  must use it (the sign step at the sign), not a front-loaded manual. This game
  has three good ones (sign, strip hint, vehicle refusal) and misses the two
  that matter most (first search-hold, first placement).
- **Breadcrumb** — persistent, low-effort guidance toward the *current* goal:
  objective text + distance + a direction cue that survives looking away.
  Today the objective line is text-only; the 5 m-bucketed distance emitted by
  `objectives.js:84-89` is discarded by the shell (`web/game.js:6876`
  destructures only `{step, index}`).
- **Gating (hard vs soft)** — hard: an action is refused until a condition is
  met (vehicle day-gate `web/game.js:3806-3813` in spec §1.2; build only at the
  site `web/game.js:5143-5145`). Soft: guidance raises/lowers the cost of the
  right action without refusing others. Day 1 onboarding needs *more soft
  gating* (named next action), not more hard gates.
- **Closed loop** — action → immediate, legible feedback → next goal. The bike
  refusal and the sign toast close their loops; a search that shows no haul
  delta (QA2 M2) and a build tap that places nothing (QA2 M1) leave the loop open.
- **Drop-off cliff / post-chain void** — the point where directed goals run out
  before the player's first *self-authored* goal exists. Here: Town Hall reached
  → generic "survive/build/hold" with night coming and no first-build lesson.
- **Softlock (design sense)** — a state the player cannot recognise or escape,
  even if the code is not literally stuck: riding the wrong way on a 795 m leg
  with no distance feedback feels identical to one.

## The flow as built (evidence spine)

| Beat | What the player sees | Source |
|---|---|---|
| Title | 5 modes; pitch copy describes the *skate scoring* game; "Best score" is a skate stat. Survival is a `small` line: "scavenge, build at the strip, and survive the night swarm. No timer." Controls line is desktop-first ("Arrows or WASD… Space to ollie"), phone mentioned second. Camera already sits at the west entrance (the survival spawn). | `index.html:151-162`; `web/game.js:6972-6979` |
| Tap Begin · Survival | Three texts race: desktop hint ("E to search or fight", 7 s), survival toast ("Scavenge, build, survive the night swarm.", 4 s), and the 5 s intro card ("Ride in. Scavenge. Build. Survive the swarm."). HUD root is `pointer-events:none`, so the card doesn't block input — it competes visually. | `web/game.js:5849-5858,5944-5951`; `web/survival_hud.js:34-36,425-448` |
| Spawn (min 0–1) | Face the sign board on the south shoulder; QUARANTINE board, barricade with a skate-sized gap south of the burnt car, BRIDGE OUT board ahead. Needs bars read 100/100/80/80; haul reads six zeroes. | `web/entrance.js:3-5,172-266`; QA2:111-113 |
| Objective 1 — sign | "Pass the Rogersville town sign" (1536,−2430, r16 ≈44 m). Hint toast only fires *after* completing it. | `web/game.js:6845-6847` |
| Objective 2 — strip | "Reach the US-72 strip" (2255,−2655, r45, ≈795 m leg). Best lesson in the game is a 3.6 s toast on step entry: "Follow US-72 east. Search what you pass." Loot nodes (≤10, 55 m spacing) line this leg. | `web/game.js:6848-6850,6862-6868,6886` |
| First scavenge | Prompt: "E / USE · Search the crate"; search takes a 1.2 s hold (`web/scavenge.js:42`). "Hold" is never stated. QA2: prompt reached once (qa2c screenshot), haul delta never recorded; 17-point entrance→strip scan found `nearby()=None` everywhere (M2). | `web/game.js:6871`; QA2:117-121,159-165 |
| Objective 3 — hall | "Find a place to hole up: Town Hall" (2318,−2568, r24, ≈107 m north of strip). Completion toast: "Town Hall reached. Now survive the swarm." Bike early-unlocks here. | `web/game.js:6851-6853,6888-6893,3903-3906` |
| First build | Build is site-gated (survival: only at the US-72 site); entry is an icon-only 🔨 corner button (aria-label only) plus B key / pause button. Build mode pauses the clock — learner-safe. QA2: every placement needed the `basePlaceAt` probe after a canvas tap placed nothing (M1; partly superseded per brief). | `web/game.js:5003,5126-5131,5139-5149,6419-6420`; QA2:122-125,152-158 |
| First raid/night | Chain done → objective line becomes "Survive the swarm — build and hold" (then enemy counts at night). No objective ever says "build before dark" or names the site; the clock (Day 1 = 240 s) is the only pressure cue. Chain geometry ≈946 m ≈130–160 s realistic ride — Day 1 fits with ≥80 s spare only on a near-perfect line (spec §3). | `web/game.js:5557-5559,6884-6891`; OBJECTIVES_DAYGATING_SPEC:117-123 |
| Interruption | Progress is banked per step and restored by replay (muted), so reload/death resumes the *step* — but the player respawns at the entrance, with no text explaining the rewind. | `web/game.js:5874-5887`; spec:95-113 |

## Minute 0 → 10, new phone player (cold, no probes)

- **0:00–0:30 — choosing.** The panel's headline sells tricks and "2,500 in two
  minutes"; survival is one small line under the big button. Best score shown is
  irrelevant to survival. A first-timer can pick the right button and still
  carry the wrong mental model (score chase vs. scavenger). *Lost risk: low-moderate.*
- **0:30–1:00 — three voices at once.** Desktop hint (E/WASD), toast, and intro
  card all speak in the first 7 s; none names the phone verbs actually on screen
  (Go, Use, drag-to-look, 🔨). The load-bearing words — "Ride in. Scavenge.
  Build." — scroll past during the one moment the player is orienting. *Lost risk: moderate.*
- **1:00–2:00 — the sign works.** Facing, sign legibility, and a 44 m first win
  with a hint toast is a textbook teachable moment. The barricade gap is the
  only friction: barriers + burnt car read as "closed" (the board literally
  says TOWN CLOSED) and the skate gap is south-side and subtle. *Lost risk: low.*
- **2:00–4:00 — the long leg.** 795 m east with text-only guidance. If the player
  drifts (field cross-country, bridge-out detour confusion, camera drag instead
  of steering), nothing pushes back: no distance, no "east" in the objective
  line itself (it's only in the one-time hint toast), minimap street labels are
  zoom-dependent (QA2 cosmetic note). This is the longest *uninstrumented*
  stretch of the first session. *Lost risk: high.*
- **First stop — search.** Nodes sit 5–8 m off-road (level audit) and the prompt
  says "E / USE" but not "hold". A phone player taps Use, releases, sees
  nothing happen, and has no way to know it needed 1.2 s — or, per QA2 M2, may
  genuinely find no node on the direct line at all. Because haul starts at six
  zeroes, a failed search is indistinguishable from "nothing here". *Lost risk: high.*
- **4:00–6:00 — hall + the void.** Reaching Town Hall fires completion copy and
  unlocks the bike early (a real reward moment — good). Then the objective
  becomes a slogan. The player has never been told where the build site is, that
  🔨 only works there, or what to have ready before the swarm. Build mode
  pausing the clock is learner-friendly but undiscoverable. *Lost risk: high.*
- **6:00–10:00 — first night watch.** If they found loot and a site, the loop
  closes. If not, night arrives as an unexplained event with an empty haul and
  a novelty slogan where the objective used to be. Death re-enters the same day
  minus one item (QA2 PASS) — forgiving, but untaught. *Lost risk: moderate-high.*

## Top 5 drop-off risks (ranked)

1. **First scavenge may never pay out legibly (M2 class).** Prompt without
   "hold", nodes off the obvious line, QA2 earn unproven on every run. The
   core loop's first reward is the game's first promise ("Scavenge.") failing
   silently reads as "broken", not "hard".
2. **First build is undiscoverable, then unplaceable (M1 class).** Icon-only
   button, site-gated with refusal copy that doesn't name the site, and
   touch placement unproven without probes. Two stacked unknowns at the exact
   beat the intro promised third.
3. **The 795 m strip leg has no breadcrumb.** Distance is computed
   (`objectives.js:84-89`) and discarded (`game.js:6876`); the directional
   hint lives only in a 3.6 s toast. Wrong-way riding is indistinguishable
   from progress — a softlock feeling, not a code lock.
4. **Minute-0 text competition, desktop-first.** Title pitch (skate scoring),
   7 s E/WASD hint, 4 s toast, 5 s intro card — four channels, none naming the
   phone verbs (Go / hold Use / drag / 🔨 rises only in pause). Phone players
   learn controls by accident or not at all.
5. **Post-chain void before first night.** No sequenced "search once → build
   one piece → hold at hall" micro-goals; Day 1's 240 s clock on a
   perfect-line economy leaves little slack for a learner who stopped to
   search twice. The game teaches *arrival*, then stops teaching.

House rules respected: no new softlock is introduced by any slice below
(day-path vehicle unlocks stay primary per spec §2.1/§3; build stays
site-gated; clock-pause in build mode is retained).

## Slices (no new assets — text/flow only)

### S — copy-only, hours. Do first.

- **S1 Phone-true start hint.** Make the survival hint string touch-aware:
  "Hold Go to ride east · hold USE to search · drag to look" when touch is the
  active modality (the pad/Use button already exist, `index.html:140-145`);
  keep the keyboard string otherwise. One string site (`web/game.js:5850-5851`).
- **S2 Say "hold" at the prompt.** Change the prompt prefix copy
  (`web/game.js:6871`) so touch reads "HOLD USE · Search the crate" and
  keyboard reads "Hold E · Search the crate" — the 1.2 s hold
  (`web/scavenge.js:42`) becomes teachable at the teachable moment.
- **S3 Objective line carries its hint.** Append `step.hint` to the objective
  text instead of toast-only (`web/game.js:6885-6886`): "Reach the US-72
  strip — follow the highway east. Search what you pass." The hint already
  exists per step; it just stops expiring after 3.6 s.
- **S4 Name the site in refusal copy.** Build-outside-site toast
  (`web/game.js:5145`) → "Build at your US-72 site — ride east to the strip
  frontage." (wording per owner; the gate stays, the signpost improves.)
- **S5 Title micro-fix.** One survival clause under *Begin · Survival*
  already exists (`index.html:157`); mirror its verbs in the controls line
  for survival ("On a phone: Go / hold Use / 🔨 at the site") so the promise
  and the verbs are on the same screen.

### M — existing surfaces, no new modules/assets. Next.

- **M1 Spend the distance you already compute.** In the `onUpdate` callback
  (`web/game.js:6876`), append the emitted distance to the objective line:
  "Reach the US-72 strip · 240 m". Bucketing already happens shell-side in
  `objectives.js:84-89`; this is a read, not a new system. (Photo Tour already
  shows a "98 m · Photo spot 1" HUD pattern — precedent exists in-game.)
- **M2 First-search coach toast.** On the *first* nearby-prompt of a fresh
  profile, one toast: "Hold Use — searching takes a moment." Reuse the
  prompt/haul plumbing; fire once (bank a flag beside `objIndex` or derive
  from haul==0 && prompt seen). Closes risk #1's learnability half.
- **M3 Current-step minimap landmark.** `landmarkLabels` already includes
  "US-72 strip" (`web/game.js:2086`). Highlight/pulse the label matching the
  current step id instead of adding markers; zoom-independent minimum size
  so the label exists at spawn zoom (QA2 cosmetic note).
- **M4 Build-button teaching state.** When the player enters the site radius
  for the first time, label/pulse the existing 🔨 button once (text swap to
  "Build" via its existing aria/label path, `web/game.js:5003`) and toast
  "Your site. Tap Build — the clock pauses while you build them." Uses the
  real rule (`game.js:6419`) as the lesson.

### L — flow restructure, still no new assets. Only after S+M prove out.

- **L1 First-session micro-chain.** Extend the chain concept *below* the
  persisted 3 steps: sign → search (first node emptied) → strip → build one
  piece at site → hall → hold. Requires an `objIndex` migration note (clamp
  range, replay-restore at `web/game.js:5881-5886` reads the same constant —
  keep `SURVIVAL_STEPS` the single source per spec §5 risk note) and a
  playtest that the added beats don't breach the 240 s Day-1 budget.
- **L2 Directional breadcrumb.** Reuse the existing spot-arrow element
  (`web/game.js:46` `#spot-arrow`) pointed at the current step while the
  target is off-screen; hide on arrival. This is the full fix for risk #3;
  M1 is its cheap 80% version.
- **L3 Nightfall lesson.** Tie the existing dawn/clock warnings
  (`raidGoldenWarned`, `web/game.js:5921-5922`) to one onboarding line on
  Day 1 only: "Dusk coming — be at your site with a fence up." No new
  mechanics; closes the post-chain void (risk #5) narratively.

## Proof bar — first-session phone run (acceptance, not aspiration)

One run, real device or device-faithful Safari profile (390×844, touch,
fresh storage — no probes, no teleports, no `__rsw` calls), screen-recorded
with timestamps, HEAD + dirty list recorded at start and end (QA2's
moving-tree lesson, PLAYTHROUGH_QA2.md:18-26). SwiftShader/probe evidence
does **not** pass this bar.

Pass requires ALL of, by touch alone, unaided:

1. From title, chooses Begin · Survival and reaches the sign step unaided.
2. Completes one scavenge search with a visible haul/inventory delta
   (closes QA2 M2 for a human player).
3. Reaches the strip and Town Hall on the objective line alone (M1/M3
   breadcrumb present, or the run is still lost — record which).
4. At the site, opens Build and places ≥1 piece by touch tap/drag with no
   probe fallback (closes QA2 M1 for a human player); clock visibly pauses.
5. Reaches nightfall with the objective line naming a concrete next action
   (build/hold), not only the generic slogan — or L3 is accepted as owed work.

Fail conditions (any one): any console/page error; any step needing a probe,
keyboard, or external hint; search prompt seen but no delta after a full
hold; build opened but no placement after three genuine tries. Record the
minute-stamp where each beat completed or stalled — stalled beats become the
next S/M slice, not anecdotes.

Skipped: live playtest, balance re-derivation, and any asset/arrow art —
all out of brief. Risk knowingly carried: M1/S3 objective-line length on
390 px (line clamps to 2 lines at 11.5 px, `web/survival_hud.js:94,166`) —
keep appended distance+hint short, and verify in the proof run.
