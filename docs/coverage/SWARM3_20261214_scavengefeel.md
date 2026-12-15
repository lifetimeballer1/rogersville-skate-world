# SWARM3 — Scavenge Interaction Feel (2026-12-14)

Scope: the moment-to-moment search loop only — approach prompt, hold-E/USE
channel and progress ring, node-kill/emptied visuals, route pacing between
nodes, per-kind readability, and interruption by Hollow/raid. Code-only review
at junction HEAD `85415a4` (verified `git rev-parse --short HEAD`; no browser
run, no code edits). Files: `web/scavenge.js`, `web/game.js` (prompt/input/
swarm call sites), `web/survival_hud.js` (prompt slot), `index.html` (USE
button), `web/scavenge_test.html` (module test harness). The haul *display*
lane is `SWARM3_20261214_haulux.md`; this pass cross-refs its Gap 1 (no
"Found…" feedback) but does not re-audit inventory conversion.

## Verdict

**NEEDS REVISION — the channel works, the feel teaches nothing.**
`loot.update(dt, player, input.use)` (`game.js:6416`) runs a correct 1.2 s
hold channel (`scavenge.js:42,351-358`) that completes, converts, and
day-locks. But every cue a first-time phone player needs is missing at the
exact moment they need it: nothing says *hold* (prompt is just
"E / USE · Search the crate", `scavenge.js:280` + `game.js:6871`; the
onboarding hint says "E to search or fight", `game.js:5851` — tap language),
nothing says *stop* (cruise-through can mathematically never complete, Gap 2),
releasing the hold silently wipes progress to zero (`scavenge.js:359-362`),
completion is silent with no callback to the game layer (`scavenge.js:325-336`;
`createScavenge` exposes only `onPrompt`, `:203`), the only progress display
is a small flat ring floating up to 1.6 m above the node (`:262,314`), and at
night the same E press means "tap to fight" *or* "hold to search" with no
priority shown (`game.js:5851,6785-6800` vs `6416`). The loop is completable
in seconds once taught — it is simply never taught in the shipped UI. (The
test harness *does* say "hold E to search", `scavenge_test.html:32` — the
knowledge exists in-repo and never reached the game.)

## Glossary (6 terms)

| Term | Means | Where it lives |
|---|---|---|
| **Approach prompt** | The binary "you are in range" cue: a centre-bottom HUD pill naming the container, shown only within reach | `scavenge.js:279-288,300-309` → `game.js:6871` → `survival_hud.js:119-125,398-403` |
| **Affordance** | What a node looks like it *wants* before you are near it: silhouette, colour, glint, beacon. Today: a plain coloured box/cylinder on the shoulder, named only inside 2.5 m | `scavenge.js:25-39,230-258` |
| **Channel** | The 1.2 s hold-to-search timer. Starts when `interactHeld` is true and a node is active; completes at `SEARCH_SECONDS`; any release or node-switch resets it to 0 | `scavenge.js:42,339-363` |
| **Progress feedback** | Everything that says "the channel is advancing": the arc ring, prompt text, sound, player animation, haptics. Today: ring only | `scavenge.js:261-272,311-323` |
| **Interruption** | Anything that stops the channel without completing: releasing input, leaving the 2.5 m radius, switching the nearest node, taking a Hollow hit, fighting instead. Only the first three actually reset; hits do not | `scavenge.js:341-362`; `game.js:6785-6823` |
| **Emptied state** | A searched node's post-state: instance recoloured charcoal, excluded from prompting, day-locked until dawn refill | `scavenge.js:242,249,290-298,304`; `game.js:5901-5905,6430-6433` |

## The loop as shipped (one pass, with lines)

1. **Approach.** Nodes sit 6 m off a building wall on the road side
   (`scavenge.js:129-135`) or 9.5 m off the centreline as roadside fill
   (`:157-159`), spaced ≥55 m along an 818 m inbound route
   (`:138-147,153`; route/max/spacing wired at `game.js:6862-6868`).
   No beacon, label, or glint marks them at distance (Gap 2).
2. **Prompt.** `nearestNode` takes the closest non-empty node within
   `NODE_REACH_M = 2.5` m (`scavenge.js:43,300-309`); `onPrompt` fires the
   pill "E / USE · Search the ⟨kind⟩" (`:279-287`, `game.js:6871`), deduped
   by text. The phone USE button (104×46 px, `index.html:115-119,145`) is
   always visible in survival and never changes state near a node — only
   while held (`game.js:4026-4034`).
3. **Hold.** While `input.use` (E key `game.js:3973` or held USE button
   `:4025-4034`), `channel += dt` capped at 1.2 s (`scavenge.js:351-358`).
   No speed check: a slow orbit inside the radius also channels (Gap 2).
   The ring is placed once per node at ground + 1.95 m (`:311-316`) and its
   draw range steps in 32ths (`:318-323`). The prompt text does not change.
4. **Release/exit.** `channel = 0`, ring hidden, no message
   (`:341-346,359-362`). Switching nearest node does the same.
5. **Complete.** `complete()` grants the kind's yield (`:187-197,325-336`),
   recolours the instance charcoal (`:290-298`), clears prompt/ring. No
   callback, sound, toast, or animation hook leaves the module. Same frame,
   `syncHaulToInventory` converts wood/scrap/meds silently (`game.js:6416-6417,
   4352-4381`; display consequences = haulux Gap 1).
6. **Emptied / refill.** Emptied nodes are skipped by `nearestNode`
   (`scavenge.js:304`) — standing on one shows nothing. State persists by
   day (`game.js:4380,5901-5902`) and refills silently at dawn while the
   player is elsewhere (`game.js:6430-6433`).

## Interaction audit per kind

All five kinds share one mechanic: same 1.2 s channel (`scavenge.js:42`),
same prompt grammar ("Search the ⟨label⟩", `:16-22,280`), same ring, same
emptied recolour. Kinds differ only in box size, flat colour, label, yield
(`:187-197`), and deterministic position in the route cycle
(`wrappingText(LOOT_KINDS, i)`, `:172-176` — node 0 is always a crate,
node 1 a fridge, …). Yield amount is `1 + (index % 3)`, keyed to route
position, not kind skill (`:188`).

| Kind | Shape / size / colour (`:25-39`) | Yield (`:189-196`) | Readability verdict |
|---|---|---|---|
| **crate** | Box 0.78×0.56×0.62 m, tan `0x9a7648` | wood (both picks) | Generic box. No planks, lid, or stencil; at 10–20 m it reads as roadside clutter/debris. Best yield story (wood→build) and the worst way to learn it: a crate search changes no HUD number (haulux Gap 1). |
| **fridge** | Box 0.72×**1.52**×0.66 m, pale `0xc9ccc4` | food / water alternating by index | Tallest, palest — the only silhouette that reads at distance, but a plain slab: no door split, handle, or vents, so "fridge" vs electrical cabinet/utility box is a guess until the 2.5 m prompt names it. Ring floats only 0.41 m above its lid (best ring anchor of the five). |
| **toolbox** | Box 0.56×0.30×0.34 m, red-brown `0x8c3f32` | parts / scrap alternating | Smallest/low-est box; 0.30 m tall in grass verge is the easiest node to ride past unseen. No handle/lid line. Its scrap half converts to build metal, its parts half converts to nothing (haulux Gap 2) — the prompt gives no hint which half this node holds. |
| **duffel** | Box 0.72×0.36×0.36 m, olive `0x4f5c3f` | meds only | Near-twin proportions to a squashed crate; colour is the only cue and olive-on-grass is camouflage at the shoulder placements (`:129-135`). Nothing soft/rounded about the read. |
| **fuelcan** | **Cylinder** r0.14 × 0.56 m, orange-red `0xb04a2e` | fuel | Only non-box silhouette — distinct shape at mid-distance, but the thinnest target (0.28 m wide) and the ring floats 1.37 m above it. Fuel converts to nothing spendable (haulux Gap 3), so the most visibly "survival" node pays into the least real system. |

Cross-kind findings: every node is one instanced box/cylinder in a single
shared material (`:222-228,230-258`) with **no yaw variation**
(`makeTranslation` only, `:247`), no per-kind detail geometry, and no
distance cue of any kind. Placement is always off-road (shoulder/verge),
which maximises grass camouflage for the tan/olive kinds. Emptied, all five
collapse to the same charcoal `0x3b3d3c` (`:242,294`) — the fridge loses the
pale identity that made it readable, and an emptied crate is hard to tell
from shadow or scenery when you ride back past it.

## Top 5 feel gaps

### 1. The hold is never taught, and every slip silently wipes progress — CRITICAL
The shipped prompt is "E / USE · Search the crate" (`scavenge.js:280` →
`game.js:6871`) — no "hold", no duration, no "stop here". The one onboarding
line says "E to search or fight" (`game.js:5851`), implying a tap; the
survival intro toast says only "Scavenge, build, survive the night swarm"
(`game.js:5858`). The test harness knows better ("hold E to search",
`scavenge_test.html:32`) but the game never borrowed the sentence. Worse,
the failure mode is invisible: release the hold and `channel = 0`
(`scavenge.js:359-362`), ring vanishes, prompt unchanged — no "progress
lost", no decay, no partial credit. On phone this is brittle in three
specific ways: USE cancels on `pointerleave` (`game.js:4033`), so a finger
sliding a few px mid-hold zeroes 1.1 s of channel; the thumb must move from
Go (bottom-right pad, `index.html:60-65,70-71`) up to USE (`index.html:115`)
while stopping, a three-target choreography with no guided first search;
and a single tap on USE (the natural reading of the hint) produces *nothing
at all* — no partial ring tick is ever visible in the first ~37 ms
(`floor(progress*32)` draw range, `scavenge.js:318-322`). A first-time
player's likeliest experience is: tap USE a few times, watch nothing happen,
conclude searching is broken or needs a different verb.

### 2. Stop-or-miss approach pacing: cruise-through can never complete, and nothing says stop — CRITICAL
Reach is a 2.5 m radius (`scavenge.js:43`); vehicle ceilings are skate
8 m/s, bike 11 m/s, car 22 m/s (`game.js:197-202`). Even a perfect
diameter pass through the zone spends at most 5 m ÷ speed inside it:
**0.63 s / 0.45 s / 0.23 s — all under the 1.2 s channel** (`scavenge.js:42`).
Off-centre passes are shorter. Completing a search therefore *requires*
braking to a stop (or an untaught slow orbit inside the radius — `update`
never checks speed, `:339-362`, and the module only reads `player.x/y`,
`:305`), yet no prompt, hint, or affordance ever says "stop". The approach
is also blind: the pill pops in only inside 2.5 m (`:302-306`), there is no
beacon/glint/label at roadside distance, and fill nodes sit 9.5 m off the
centreline (`:157-159`) so a player riding the line gets zero warning before
the 0.2–0.6 s window opens and closes. Pacing tax: nodes are ≥55 m apart
(`game.js:6867`, `scavenge.js:144`) on an 818 m route with up to 10 stops
(`game.js:6866`); Day 1 is 240 s with night at 0.8 ⇒ 192 s (`game.js:98-106`),
so the tutorial ride-in is a stop-start loop against a dusk clock the player
has not been told about. The one mercy — holding USE from 30 m out works,
because the channel starts on zone entry with no fresh-press requirement
(`game.js:6416`, `scavenge.js:351`) — is accidental and untaught.

### 3. Progress feedback is one detached ring, seen edge-on — HIGH
The entire channel display is a flat `RingGeometry(0.30, 0.40)` at a fixed
ground + 1.95 m (`scavenge.js:262-272,311-316`): 0.8 m across, floating
0.41 m above a fridge lid but **1.37–1.63 m above** crate/fuelcan/duffel/
toolbox tops — visibly unattached to the small kinds. It lies horizontal in
a low chase camera (`game.js:4083` default pitch 0.12; eye height formula
`:6619-6627`), so it foreshortens toward a thin ellipse; the module test
harness hides this with a high 13 m camera (`scavenge_test.html:187-188`)
that the shipped game never uses. Depthsaving choices are good (`depthTest:
false`, `renderOrder 999`, `:264-270` — the ring shows through the rider
and walls), but there is no percentage, no prompt-text change while
channeling ("Search the crate" the whole time), no tick/complete sound, no
search animation on the rider, and no haptic — `createScavenge` has no
`onComplete`/`onChannel` hook at all (`:203,325-336`), so `game.js` *cannot*
react to the moment even where it already has `sound()` (`game.js:5726`) and
toast systems. Completion cue stack = ring disappears + box darkens.
(Silent yield display itself is haulux Gap 1; the interaction-layer point
is that the module gives the game no event to hang any feedback on.)

### 4. Completion and emptied state have no in-world verb — HIGH
`complete()` grants loot and immediately recolours the instance to a uniform
charcoal (`scavenge.js:294,325-336`): no lid opens, no door swings, no
squash/tilt, no contents glimpse, no sound. Because nodes are single
instanced boxes (`:230-258`), the emptied read is colour-only, and colour
is the weakest channel at roadside distance under fog/sun. `nearestNode`
then *skips* emptied nodes (`:304`), so revisiting one gives no prompt, no
"Empty" state, nothing — absence-of-pill is the only signal, indistinguishable
from "this scenery was never searchable". The fridge case is worst: its one
readable trait (pale, tall) is exactly what charcoal erases. Dawn refill
(`game.js:6430-6433`) silently restores base colours while the player is at
base; tomorrow's first ride re-teaches nothing because nothing visually
announces "restocked". Day-lock persistence itself is correct
(`game.js:5901-5902,4380`) — it is simply never *shown* as a state the
player can read at 10 m.

### 5. One button, two verbs: at night E fights *or* searches, and hits don't interrupt — HIGH
`input.use` drives both systems with no shared priority resolver: hold →
channel (`game.js:6416`, `scavenge.js:351-358`); rising edge → kill nearest
Hollow within 2.4 m (`game.js:6785-6800`). The hint admits the clash
("E to search or fight", `game.js:5851`) but the prompt never changes at
night: standing at a fridge with a Hollow closing, the pill still says
"Search the fridge" while a tap of the same button would kill the Hollow —
and that tap-then-release also *starts then zeroes* a channel (Gap 1).
Conversely, Hollow hits (−10 hp / 1.2 s per Hollow at contact,
`game.js:6818-6823`) do **not** interrupt the channel at all — `update`
resets only on release/exit/switch (`scavenge.js:341-362`) — so the optimal
night play is to tank-hit and keep holding, which is neither tense nor
readable: the "Hollow hit you" toast (`game.js:6821`) is the only cue, and
it overwrites the single toast slot. Spawning gives 7–14 s of approach
(24–38 m out at 2.6–3.8 m/s, `game.js:6757-6769,6802`), enough for one
search *if already stopped*, but no warning ties the Hollow to the node you
are kneeling at. Raid adds a third non-interruption: on raid nights
(day ≥4, every 3rd, `game.js:4722-4725`) the resolver fires instant base
damage at the 0.8 crossing (`game.js:6457-6459`) with **no raider actors**
(`game.js:4694-4695`) — mid-search at base, the raid banner lands while the
ring keeps filling. Searching is thus interruptible by exactly one thing:
your own grip slips.

## Slices (proposed, not implemented — owner decisions flagged)

### S — hours, copy/cue-range fixes inside existing hooks
1. **Teach the hold in every existing string.** Prompt prefix at
   `game.js:6871` → "Hold E / USE · Search the crate"; hint at
   `game.js:5851` → "Hold E to search · tap E to fight Hollow". Zero new
   systems; fixes Gap 1's discoverability half.
2. **Decay, don't zero.** On release, decay `channel` at ~2× rate instead of
   `channel = 0` (`scavenge.js:359-362`); same for node-switch (`:341-346`).
   A slipped finger costs a breath, not the whole search. (Owner call:
   decay rate / full-reset vs decay.)
3. **Anchor the ring to the node.** `placeRing` at ground + `h + 0.45`
   per kind (sizes already in `KIND_SIZE`, `scavenge.js:25-31,311-316`)
   instead of fixed 1.95 m. One-line class of change; kills the floating
   disconnect for the four small kinds.
4. **USE button state near a node.** `updateSurvivalHud` (200 ms tick,
   `game.js:5541-5553`) already runs; toggle a "near" class on `#use-btn`
   when `loot.nearby()` is non-null (`scavenge.js:373`) so the thumb target
   itself answers "now". CSS only (`index.html:115-119`).

### M — a day or so, small API additions
5. **`onChannel`/`onComplete` hooks on `createScavenge`** (signature at
   `scavenge.js:203`; completion at `:325-336` already computes the loot
   result). Game side: search tick loop + complete chime via existing
   `sound()` (`game.js:5726`), prompt shows "Searching… 62%", found toast
   (coordinate with haulux S1 so the two lanes don't double-toast), rider
   crouch/kneel while channel > 0. Fixes Gap 3's missing events.
6. **Billboard or tilt the ring to camera** (needs the camera passed into
   `createScavenge`, or ring `lookAt` from game per frame) and start it at
   segment 1 (draw range `max(1, …)`, `scavenge.js:318-322`) so the first
   frame of holding is visible. Fixes Gap 3's edge-on thinning.
7. **Approach affordance without new art:** an instanced glint/beacon
   pillar above *unemptied* nodes only (one extra draw call; budget is 6,
   `scavenge.js:44,408-410`), hidden per-kind as instances empty — or a HUD
   distance line ("Crate · 18 m") reusing the prompt slot's styling
   (`survival_hud.js:119-125`). Fixes Gap 2's blind approach. (Owner call:
   diegetic beacon vs HUD range cue.)
8. **Night priority prompt.** When a Hollow is within ~4 m and a node is
   active, prompt reads "Tap E: fight Hollow · hold: keep searching" and a
   Hollow hit pauses (not zeroes) the channel with a visible ring flash.
   Touches the resolver both systems share (`game.js:6416` vs `:6785-6800`).
   Owner decision: fight-priority, search-priority, or hold-to-fight.

### L — deliberate, feel/route redesign
9. **Per-kind search verbs and times.** Fridge door swings (2 s), crate lid
   flips (1.2 s), fuelcan tips (0.7 s) — separate small meshes per kind
   instead of one instanced box; emptied = lid stays open / door ajar,
   readable at 10 m. Breaks the single-instanced-box economy
   (`scavenge.js:230-258`) consciously; keep ≤6 draw calls via per-kind
   lid instances.
10. **Route beyond the ride-in.** Nodes exist only on the spawn→strip
    corridor (`game.js:6862-6868`); after Town Hall (`game.js:6851-6853`)
    the daily loop is re-riding the same 818 m with a fixed kind cycle
    (`scavenge.js:172-176`). Add town-interior/base-loop node sets and a
    seeded (not position-fixed) kind/yield assignment (`:175,187-197`)
    so return trips search new ground.
11. **Split the verbs on phone.** A dedicated tap/hold resolver (or a
    second button) so search and fight stop sharing one rising edge;
    include vehicle dismount/stop semantics — today a car search means
    stopping a 4.9 m sedan with its nose in a 2.5 m radius of a shoulder
    box (`game.js:201`, `scavenge.js:43`).

## 390×844 phone proof steps (player-path, for the local run — not run here)

Fresh profile; note any probe-seeded state as mechanism proof per
`SWARM_20261214_qa.md`. Capture at 390×844, default chase pitch
(`game.js:4083`).

1. **First node, unaided.** New survival run; ride the inbound route
   without touching USE. Screenshot at ~30 m, ~10 m, and on entry.
   Record: when is the first node *identifiable as a searchable kind*
   before the pill appears? (Today: pill only ≤2.5 m.)
2. **First search, tap vs hold.** At node 1, tap USE once (screenshot 0.3 s
   after), then hold. Screenshot mid-channel (~0.6 s). Pass = hold
   instruction understood unaided, ring clearly readable in chase view,
   prompt reflects progress. (Today: expected tap = nothing; ring thin and
   floating — verify per kind, fridge vs toolbox.)
3. **Release at ~50%.** Hold to half, release, screenshot; re-hold,
   screenshot. Record retained progress and any "lost" cue. (Today:
   zeroed, silent.)
4. **Roll-through.** Hold USE from 30 m out at skate cruise, ride straight
   through the node centre. Record: channel starts on entry? completes or
   resets on exit? time-in-zone vs 1.2 s. Repeat on bike/car if unlocked.
   Pass = either a taught stop, retained progress, or a prompt that says why
   it failed.
5. **Kind lineup.** Search one of each kind in route order (crate, fridge,
   toolbox, duffel, fuelcan — guaranteed by `scavenge.js:175`). For each,
   screenshot unemptied at 10 m and emptied at 10 m. Pass = tester names
   kind and state from the screenshot alone.
6. **Emptied revisit.** Same day, ride back over the first emptied node.
   Record prompt (expected: none) and whether state is distinguishable from
   never-searchable scenery. Then advance to next dawn (label any
   probe) and re-approach: is refill visible/announced?
7. **Night interruption.** Label mechanism seeding if `__rsw` is used to
   reach dusk (Day 1 nightfall = 192 s, `game.js:98-106`). At a node after
   Hollow spawn: (a) hold-search while a Hollow closes — record hit
   feedback and whether the ring survives; (b) tap-fight the Hollow —
   record channel effect and prompt priority; (c) on a raid night
   (day ≥4 cadence, `game.js:4722-4725`, probe-labelled), search at the
   0.8 crossing and record banner vs ring behaviour.
8. **Thumb slip.** Hold USE, slide finger ~10 px off the button and back.
   Record: cancel timing, progress retained?, USE button visual state
   through the slip (`game.js:4028-4033`).
9. **Vehicle stop.** If a car is unlocked, approach a node at speed,
   stop, search from the driver's seat position. Record node/ring
   visibility vs the vehicle body (reach is from player centre,
   `scavenge.js:305`; car length 4.9 m, `game.js:201`).

Pass bar overall: steps 1–6 player-path only; steps 7–9 label any probe use.
