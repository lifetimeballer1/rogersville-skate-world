# Rogersville: After the Quiet — Game Fun Plan

Status: plan, 2026-12-22. Docs only. No code in this PR.
Audited build: `feat/rogersville-skate-world` at `802f59b7` (local HEAD, includes
atmosphere S1–S8 and PR #391 character models). Live URL checked:
<https://lifetimeballer1.github.io/rogersville-skate-world/>.
Open, not merged: PR #380 `feat/story-slice-5-tollmen` (head `a86ae8f8`, merge-base
`958b22b1`).

Owner: Boss. Decision owner: Jesce. This plan has no end date. It is a
persistent queue: each milestone ships, is played on a phone, and is judged on
the evidence it leaves behind.

Labels used in this document:

- **[RUN]** — I did this in the browser on the live build or on local HEAD and
  saw the result. Screenshot attached.
- **[RUN·hook]** — I did this in the browser, but the story step was driven by
  the build's own debug hooks (`window.__rsw`, `debugSlice.teleport`,
  `earlyStoryAction`, `pressUse`, `survivalUseAction`, `closeStoryCards`)
  instead of natural play. Labelled separately because it proves the wiring,
  not the feel.
- **[READ]** — I only read the source or data. Not played.
- **[JUDGMENT]** — my design call. Not a measurement.

Terms: **Hallow** = the quiet ones (user-facing word; internal ids still say
`hollow`). **Shepherds** = the saboteurs who took Sam. **Tollmen** = the larger
faction that arrives late and held Eli prisoner. **Fun** is defined in §1 in
testable terms.

---

## 0. The one paragraph

Rogersville: After the Quiet is an open-world skate survival game played first
on a phone. Eli Thadberry rides into Rogersville with a dead woman's letter,
takes an empty lot at 1205 Turner Lindsey, and tries to make a place that
holds: loot by day, build by dusk, hold the dark, and follow a broken radio
voice into a town that needs him and a little brother who does not know him.
The player should feel **capable** (the board, the swing and the build all
answer at once, on a thumb), **exposed** (the haul is at risk until it is
banked), **attached** (the lot and the people in it change because of what the
player chose), and **curious** (every night adds one new thing that can come
for the fence). "Fun" here means five testable things: the core loop gives one
real decision every 90 seconds; the first 10 minutes teach the whole loop and
end with the player knowing the next thing to do; the first night shows a
readable threat and a defense that visibly worked; the first weighted choice
changes both the next fight and a later character beat; and at any moment the
player can say out loud what they are doing and why.

---

## 1. What "fun" means here — testable definitions

These are the acceptance tests for the whole plan. They are written so a
tester can open the build at 390×844 and mark pass or fail.

### 1.1 The core loop

**Loop:** ride out → read the place → take the risk (loot noise, a fight, a
mission choice) → carry the haul through the clock → bank it at the lot → spend
it on the fence, the generator and the next ride → meet the night → read the
dawn report → pick the next target.

**Testable definition.** In any 5-minute stretch of Survival, after the first
10 minutes, a player makes at least 3 decisions with a visible trade-off and
sees the consequence of each (loot noise brought a Hallow; going home early
saved the haul; spending wood on the gate meant no torch). Pass = 4 of 5
first-time testers say "I chose X and Y happened" at least twice in 15 minutes
without a prompt.

**Today [RUN·hook][READ]:** the loop's parts exist (loot, clock, haul, base,
night ramp, dawn report). Four things break it: the guide and the story fight
each other (§2.2), the lot the guide sends the player to is the wrong lot
(§2.1), night 1 has no threat at all (`web/night_ramp.js:31` `hollowCap: 0,
raidCount: 0`), and the Tollmen late arc resolves without a choice in the
merged build (§2.4).

### 1.2 The first 10 minutes

**Testable definition.** From "New game" on a phone, at 390×844, with no help:

| Minute | Must happen | Pass condition |
|---|---|---|
| 0–1 | Title → Begin → arrival card → Ruth's letter → board under the feet. Player has pushed off once. | 5 of 5 testers are riding within 60 s. |
| 1–3 | First cache looted with one tap; player sees the haul and the clock. | Tester can say what they are carrying and what the clock means. |
| 3–6 | Objective plate names one place, one verb, a distance in metres that is true; radio crackles "…help…". | Tester reads the plate and goes the right way without asking. |
| 6–8 | One real choice: loot a second, louder cache, or turn back; fight or slip past. | Tester makes a choice unprompted. |
| 8–10 | Player is at the lot, has built or placed one thing, and can state what to do next. | 4 of 5 testers can state the next step. |

**Today [RUN·hook]:** minutes 0–2 pass (arrival card, letter, board; see
`live_arrival_card.png`, `phone_arrival_390x844.png`, `phone_letter_390x844.png`).
Minutes 3–10 fail. At 390×844 after the first cache the guide plate reads
**"RIDE TO THE … Step 3 of 12 · 3.4 km"** while its own hint says "Follow Turner
Lindsey about 140 m to 1205" (`phone_step2_cache_390x844.png`). A player who
follows it skates 3.4 km to the wrong lot. After the story steps begin, the
story objective is replaced by the guide, and the guide never completes in the
story flow (§2.2).

### 1.3 The first night

**Testable definition.** By the end of game night 1 the player has (a) seen one
readable threat that did not come out of nowhere, (b) done one thing that
visibly changed the outcome (barricade, lamp/torch, noise avoided, a fight won
or a clean escape), (c) read a dawn report that names what they did and what
it cost, and (d) kept or lost haul for a reason they can name.

**Today [RUN·hook][READ]:** night 1 has zero Hallows and zero raiders
(`web/night_ramp.js:31`). Night 2 brings 1 Hallow; night 3 adds a door
silhouette event; night 4 is the first raider (`web/night_ramp.js:33,36,38`).
The first night is a sleep button, not a night. The death screen exists and
reads clearly on a phone (`phone_death_day3_hazard_390x844.png`); I did not
see a dawn report in this run, so its copy and layout are unverified.

### 1.4 The first choice with weight

**Testable definition.** A choice is weighted when it (a) is the player's to
make (no automatic line, no default pick), (b) changes something within 10
minutes (a fight, a price, a door, wanted level), and (c) changes something
hours later (a character beat, an ending card, a road that closes). The player
must be able to say what they gave up.

**Where it lands:** two candidates. The first mechanical one is E5 (how the
hunter is made to talk) in week 1. The first story one is M1 (hide Sam, send
him away, or hand him in) at 1205, and L2/L3 (pay, run, ally or go criminal at
the Redrock checkpoint; contradict, play along or leave at the Pike roadside
stop) once Tollmen arrive.

**Today [RUN·hook]:** the early and mid arcs have real choice cards (hunter,
Sam, Shepherds; `phone_sam_choice_390x844.png`). The late arc does **not**: every
late Use press takes the first action in a hard-coded chain
(`web/game.js:13787-13804`: `pay-toll` if ≥ 4 chits else `run-roadblock`; `pike-play-along`;
`tell-families`). Result in my run: `pikeStance: play-along`,
`resolveChoice: families`, `ledgerFound: false`, `mainDone: true`, no ending, no
completion card (§2.4). PR #380 adds those cards but is not merged.

---

## 2. Step 1 — QA of the real build, harsh and honest

### 2.1 Method, what ran, what did not

**Environment.** Cloud browser, Chromium, software GL (SwiftShader, about 2
frames per second). Local server: `python3 -m http.server 3019` on 0.0.0.0 at
HEAD `802f59b7`. Phone size: same-origin wrapper
`docs/evidence/fun_audit/phone_wrapper.html`, a 390×844 iframe on `/index.html`,
driven in the cloud tab and evaluated inside `frame.contentWindow`.

**Two limits I will not hide:**

1. **No natural timing.** The software renderer runs at ~2 fps and the clock
   credit caps at 0.05 s per frame, so game time moves at about 0.1×. Riding
   3.4 km, fighting Hallows unassisted and sitting through a full 10-minute day
   are not practical here. I used the game's debug hooks and teleports for
   story progression (`[RUN·hook]`). That proves triggers, text, HUD and state;
   it does not prove feel.
2. **No touch pointer.** The wrapper is a mouse-pointer page, and the touch
   HUD only mounts when `(pointer: coarse)` matches (`web/touch_hud.js:325`
   [READ]). So my 390×844 captures show **no stick and no orb buttons**. The
   orb layout and sizes are [READ] from `web/touch_hud.js:253-283`, not seen.
   No real iPhone, no thermal test, no Safari test.
3. **GitHub Pages SHA not confirmed.** The desktop title and first-frame
   captures (`live_*.png`) came from the live URL. I did not verify which SHA
   Pages serves. Every phone capture came from local `802f59b7`.

**Run log [RUN·hook]** (390×844 unless noted; each line = one evaluated action
followed by state read + screenshot):

1. Title → Begin → arrival card → letter → board → loot first cache (+2 cloth) →
   guide step 3. *(live_title_desktop.png, live_arrival_card.png, live_letter.png,
   phone_title_390x844.png, phone_arrival_top_390x844.png, phone_arrival_bottom_390x844.png,
   phone_letter_390x844.png, phone_help_card_390x844.png, phone_step2_cache_390x844.png)*
2. Day clock support: `help1` fired at cycle 305 of 600 on Day 1 (progress
   ≥ 0.5, i.e. ~300 s). Help card fits the phone.
3. Trap at HELP_SITE (420, −980) → `hunter-coming` → escort auto-advances to town.
4. Hunter interrogate dialogue → silent → beat (3 hits) → week state.
   Deadline Day 8, chip reads "ONE WEEK · 7 DAYS LEFT".
   *(phone_hunter_dialogue_390x844.png)*
5. Hallow watcher card → Nathan dialogue → `nathan`.
   *(phone_watcher_week_390x844.png, phone_nathan_dialogue_390x844.png)*
6. Town square → defend: 3 Hallows, 3 council. Three Hallows × 2 swings →
   `council`. *(phone_street_fight_390x844.png)*
7. Council dialogue → `power-out` → generator repair → `power` (lights on).
   *(phone_council_dialogue_390x844.png)*
8. 1205: `make-home` → `early-done`. Mid auto-glimpse → sneak → hide → Sam
   choice card → hide → defend card → fences placed 6/6 → Day 3 Shepherd search
   (3 Shepherds, Sam's yard, radio card) → `mid-done`.
   *(phone_sam_choice_390x844.png, phone_shepherd_search_390x844.png)*
9. Late auto-seals → `checkpoints`; auto `run-roadblock` (wanted 1) → council →
   auto `pike-play-along` → bounty → auto `tell-families` (`ledgerFound: false`,
   `mainDone: true`) → `late-done`. Toast: "Tollmen hold the highway or they
   do not. Eli still finishes the ride. Main story stays open to the end."
10. Reload / save: story and mid-late state restored (early-done, late-done,
    mainDone, resolveChoice families, trust, powerRestored, Day 3).
11. Stood at PIKE_SITE (2180, −2650): health 43 → 23 → 13 → death screen.
    *(phone_death_day3_hazard_390x844.png)*
12. Woke at base (154, −680): guide still reads "CLAIM THE W… Step 4 of 12 ·
    3.2 km"; toast "Build in survival only at your site"; "Move base here /
    Archives your current lot" pill drawn over the health bar.
    *(phone_after_wake_base_390x844.png)*
13. `weapons.pickupList()`: 6 weapon pickups on the map — crowbar 25 m from
    home, wrench 1,153 m, bat 2,180 m, flashlight 2,681 m, hammer 2,795 m,
    knife 2,865 m. No pistol, shotgun or rifle.

**Honest verdict.** The world looks good and the story wiring is real and
survives reload. But as a game to pick up on a phone today: the first ten
minutes send the player 3.4 km the wrong way, the late game plays itself, the
story's final scene kills you, and the phone layout lets buttons sit on top of
story text. It is not yet a functioning game. It is a good-looking world with
a story engine bolted on.

### 2.2 Findings, ranked

Severity: **S1** blocks a new player from finishing or understanding; **S2**
breaks a core promise; **S3** friction or looks unpolished; **S4** polish.

| # | Sev | Finding | Evidence | Fix lives in |
|---|---|---|---|---|
| 1 | S1 | **The guide sends the player 3.4 km to the wrong lot.** After the first cache the plate reads "RIDE TO THE … Step 3 of 12 · 3.4 km" while the hint says "about 140 m to 1205". The target is `lee-st-house` (2196, −2446), 3,372 m away; the story's home is `turner-1205-white-house` (154, −683). After "wake at base" at 1205 the plate reads "CLAIM THE W… Step 4 of 12 · 3.2 km". | [RUN·hook] measured 3371.7 m and 3.2 km; `web/survival_save.js:327,350,403` default `siteId: 'lee-st-house'`; `web/guided_start.js:361-394` resolves the house from that site; `web/story_state.js:271` `HOME_SITE`; `data/game/base_sites.json:21-26` (`lee-st-house` centre 2196, −2446) and `:5-11` (`turner-1205-white-house` centre 154, −683); `phone_step2_cache_390x844.png`, `phone_after_wake_base_390x844.png` | F1 |
| 2 | S1 | **Two objective systems fight; the player sees only one.** When the guide is active the story objective plate is hidden (`body.survival-mode #rsw-survival-hud .sh-objective{display:none}` unless `.sh-on`), and the guide stays on its own 12-step track (board → loot → 1205 → claim → barricade → 3 sedan parts → morning → chapel → strip). In the watcher, street fight, Sam and Shepherd beats the plate showed the guide, not the beat. | [RUN·hook] `phone_watcher_week_390x844.png`, `phone_street_fight_390x844.png`, `phone_shepherd_search_390x844.png`; `index.html:995-997`; `web/guided_start.js:20-33` | F1, F2 |
| 3 | S1 | **The late arc has no choices in the merged build.** Every late Use press runs `applyMidLateUse` with `{ anywhere: true }`, which picks a hard-coded action: `pay-toll` if ≥ 4 chits else `run-roadblock`; `pike-play-along`; `tell-families`. `advanceMidLateStory` accepts `ctx.anywhere` in pike/resolve, so Use anywhere advances the beat. End state `mainDone: true`, `ledgerFound: false`, no ending, no completion card. | [RUN·hook] state dump after step 9; `web/game.js:13787-13804`; `web/mid_late_arcs.js:828,857,868-873`; `phone_death_day3_hazard_390x844.png` (state after) | F8 (after PR #380 merges) |
| 4 | S1 | **The story's Pike/resolve scene stands in a hazard and kills the player.** PIKE_SITE is exactly POI (2180, −2650) which carries `h_strip_1` (fire, r 10) and `h_strip_2` (noise, r 12). Standing there took health 43 → 23 → 13 → 0 and produced the Day-3 death screen. A player who follows the Tollmen lead can die during the main story's climax without a fight. | [RUN·hook] health readings; `web/mid_late_arcs.js:98`; `data/game/pois.json:104-110`; `phone_death_day3_hazard_390x844.png` | F8 |
| 5 | S1 | **Guns are not in the loot table.** `spawnLoot` defaults to 6 spots (`web/weapons.js:290`) and the order is tools first (`LOOT_ITEM_ORDER`, `web/weapons.js:278-281`). The live pickup list is crowbar, wrench, bat, flashlight, hammer, knife. Pistol, shotgun and rifle never spawn as pickups; raiders drop bat / flashlight / rifle (3 rounds) in cycle, and the first raider is night 4. `grantLiveFirearm` is debug-only. A player can go days without firing a shot, and pistol/shotgun are unreachable in normal play. | [RUN·hook] `pickupList()` output; [READ] `web/weapons.js:143-240,278-290,750-760`; `web/game.js:14778` | F4 |
| 6 | S2 | **Phone: side buttons sit on top of story cards.** Build/Map/Kit are 46 px circles at right 10 px, top 150 / 204 / 258 px with higher stacking than the in-HUD cards (`#rsw-survival-hud` z 7). They cover the right edge of the arrival card, letter, watcher radio card, and the Nathan, hunter, council and Sam dialogue cards. A round "Board" badge also lands on card text in the fight shot. | [RUN·hook] `phone_arrival_top_390x844.png`, `phone_letter_390x844.png`, `phone_watcher_week_390x844.png`, `phone_nathan_dialogue_390x844.png`, `phone_hunter_dialogue_390x844.png`, `phone_council_dialogue_390x844.png`, `phone_sam_choice_390x844.png`; `index.html:1016-1019`; `web/survival_hud.js:57,296-309` | F13 |
| 7 | S2 | **Phone: the letter card is cut off and the close control is below the fold.** The screenshot shows the letter body ending mid-line ("—Mama" cut) and no visible Next/Close; the panel is `max-height: 100%` inside the card with inner scroll. Same pattern in the letter's call section. | [RUN·hook] `phone_letter_390x844.png`; `web/survival_hud.js:243-268,280-294` | F13, F1 |
| 8 | S2 | **Phone: dialogue cards hide their own choices.** At ≤ 430 px the talk card max-height is 38vh capped at 320 px (`index.html:502-506`; survival mode raises to 48vh/400 px, `index.html:508-512`). In the council dialogue only choice 1 is visible; choices 2, 3 and "Walk away" are below the scroll with no cue. The same inner scroll puts the radio card's OBJECTIVE line under the fold. | [RUN·hook] `phone_council_dialogue_390x844.png`, `phone_watcher_week_390x844.png`; `index.html:490-512` | F13 |
| 9 | S2 | **Phone: the "Move base here — Archives your current lot" pill overlaps the health bar** every time the player stands on the 1205 lot. It also shows a destructive-sounding action as the default on the home lot. | [RUN·hook] `phone_sam_choice_390x844.png`, `phone_shepherd_search_390x844.png`, `phone_after_wake_base_390x844.png`; [READ] `web/base_build.js`/`web/survival_hud.js` (pill copy) | F13 |
| 10 | S2 | **Toast is clipped on the left at phone size.** A loot toast read "ound 2 cloth · Common". | [RUN·hook] `phone_step2_cache_390x844.png` | F13 |
| 11 | S2 | **The story's week counter does not produce a fail or an arrival.** It counts down ("ONE WEEK · 7 DAYS LEFT" → "ONE WEEK UP · SHEPHERDS HERE") and the code explicitly "never a fail state" (`web/survival_hud.js` comment above `.sh-week`). At "SHEPHERDS HERE" nothing visible happens unless the mid arc is opened by another trigger. That is a promise the HUD makes and the world does not keep. | [RUN·hook] week chip read at Day 3 + "5 DAYS LEFT" after the late arc and death/revive; [READ] `web/story_state.js:454-466`; `phone_watcher_week_390x844.png`, `phone_after_wake_base_390x844.png` | F3, F9 |
| 12 | S2 | **The tutorial and the story teach different games.** The 12-step guide sends the player to claim a lot, barricade it and collect three sedan parts before morning; the story sends the player to the outskirts, the town and back to 1205. The sedan is never mentioned in the story; the story never mentions the sedan. A new player cannot tell which is the "real" game. | [RUN·hook] guide plate on every story shot; [READ] `web/guided_start.js:20-33,40-53` | F1, F12 |
| 13 | S2 | **Night 1 has no threat, so the night loop is taught by nothing.** Night 1: cap 0, raid 0. First Hallow night 2, first raider night 4, night 10 cap 16 / raid 4, and after night 10 the table just holds (no ending, endless days). | [READ] `web/night_ramp.js:31-46`; `web/day_cycle.js` `DAY_TABLE` | F7 |
| 14 | S2 | **Day 1 is 600 s and the older docs still say 240 s.** Day lengths 600 / 660 / 720 / 780 / 840 s then fixed; night at 0.8; sleep from 0.62; golden at 0.5. `help1` fires at ≥ 0.5 (~300 s) [RUN·hook, cycle 305]. Any pacing math that uses 240 s is wrong; the 1.3.1 "first 10 minutes" test must be written against 600 s. | [RUN·hook] help card timing; [READ] `web/day_cycle.js` | F1 doc fix |
| 15 | S2 | **No ending exists in the merged build.** `late-done` sets `mainDone` and toasts that the main story stays open; no ending card, no "new game +" hook, no credit, no summary of choices. | [RUN·hook] step 9; `web/mid_late_arcs.js:866-873`; `web/game.js` `applyMidLateEvent` (late-done branch) | F11 |
| 16 | S3 | **No phone touch controls were exercised.** The touch HUD mounts only on a coarse pointer; the phone orb rail puts up to 9 buttons (Radio, Use, Sneak, Dodge, Swing, Cycle, Walk, Go, Ollie) plus the stick on one screen, with 44–52 px slice orbs and 10 px labels. | [READ] `web/touch_hud.js:253-283,325` | F13 |
| 17 | S3 | **Camera at the town square gave a full-screen brick wall** after a teleport to (2325, −2553) (camera boom `allowedSm` 6.85). Likely a harness artifact of landing inside geometry, but it is unverified in natural play and needs a collision check near the Town Hall. | [RUN·hook] | F13 |
| 18 | S3 | **Old "PASS" evidence is not play evidence.** `docs/evidence/story_slice1..4/harness.html` pages are 2D canvas drawings ("SCENE IS A HARNESS DRAWING, NOT A 3D GAME RENDER"), and the JS tests are logic walkers/static guards (`tests/js/story_slice*_test.mjs`, `mid_late_arcs_test.mjs`). They prove state machines; they did not catch any of the seven S1/S2 phone and mission failures above. | [READ] `docs/evidence/story_slice4/harness.html`; `tests/js/` | F0, all |
| 19 | S3 | **`docs/qa-log.md` is stale** (last loops Dec 16, head ~`a3ed61d`). No `ATMOSPHERE_VFX_PLAN.md` exists in the repo (asked for in the brief); the atmosphere record is `docs/evidence/atmosphere_s8/README.md`, which itself says phones stay on the low post preset until a real iPhone test. | [READ] | F0 |
| 20 | S3 | **Death at Day 3 cost 2 cloth, 1 wood, half health and "same day, still daytime"** — and the story state is preserved. The death screen copy is clear and the buttons are big; this is the best-written card in the build. Keep it. | [RUN] `phone_death_day3_hazard_390x844.png` | keep |
| 21 | S3 | **The week chip and guide plate use ~40% of the top width**; with the clock (154 px, top right) and the resource strip, the top band at 390×844 is full. The guide label truncates to "RIDE TO THE …" and "CLAIM THE W…". | [RUN·hook] `phone_after_wake_base_390x844.png`, `phone_step2_cache_390x844.png`; `index.html:995` (`width:min(56vw,218px,calc(100vw - 182px))`) | F13 |
| 22 | S3 | **The arrival card is taller than the phone viewport** (top and bottom shots differ; "Begin" needed a scroll in the wrapper). | [RUN·hook] `phone_arrival_top_390x844.png`, `phone_arrival_bottom_390x844.png` | F13 |
| 23 | S4 | **Guide hint says "Follow Turner Lindsey about 140 m to 1205"**; true from 1295 (26, −630) to 1205 (154, −683) is about 139 m. The hint is right; the target is wrong. | [RUN·hook]; `web/guided_start.js:42` | F1 |

### 2.3 What is real and worth protecting

- **The look.** Atmosphere S1–S8 plus the PR #391 cast: the title, the letter
  paper, the arrival card's ink-and-paper style, the warm lights in town, the
  night lighting. Screenshots `live_title_desktop.png`, `phone_title_390x844.png`,
  `phone_step2_cache_390x844.png` (background), `live_after_begin.png`.
- **The story engine.** The early chain (`help1 → help2 → investigate → trap →
  hunter-coming → caught → town → silent → week → nathan → della → defend →
  council → power-out → power → home → early-done`), the Sam arc
  (`glimpse → sneak → hide → defend → search → kinship → brothers → secret →
  mid-done`) and the fail-forward lead system (`FAIL_FORWARD`,
  `failForwardLead`) are real, trigger correctly, and survive reload.
  `mid_late_arcs_test.mjs` and `story_slice*_walker.mjs` cover worst cases.
- **The phone HUD's visual language.** The paper plates, the clock dial, the
  needs bars, the week chip, the death card. The design is distinctive.
- **The text.** The letter, the death screen and the dialogue lines are short,
  voice-true and readable. The Bible's voice is in the build.
- **The atmosphere record.** `docs/evidence/atmosphere_s8/README.md` is honest
  about what was and was not tested.

---

## 3. Gap list — has, missing, why it hurts

Each row is "what the build has" → "what a finished AAA-feeling phone game needs"
→ the player-visible symptom today.

### 3.1 Story and missions

| Area | Has | Missing | Symptom today |
|---|---|---|---|
| Mission frame | Beat chain, dialogue cards, radio cards, fail-forward leads | A mission object: ask, why, stakes, steps, reward card, completion card. Nothing tells the player a beat is done or what they earned. | Beats end in a state change and a toast; no closure, no reward. |
| Mission ordering | Early and mid chains run in order | One authority for "what now". Guide and story both write the HUD. | Guide wins the plate; story beats happen with the guide still pointing elsewhere. |
| Early arc E1–E8 | All 8 beats wired and reached [RUN·hook] | Voice "help" as a sound/word card; scripted escort feel; interrogation that is a scene, not a click; watcher behaviour that does not chase; Della and council optional for the main line (Bible). | Beats are readable cards between teleports. |
| Mid arc M1–M6 | All stages wired, choice cards, fail-forward | On-screen Sam presence in every stage, visible trust, a reorder so the brand secret (M5) lands before kinship (M6) as the Bible lists, consequences that show. | Sam exists as text, a card and a prop; not as a person you meet. |
| Late arc L1–L6 | State chain, wanted hooks, ledger flag | Choice cards, Pike scene, seals/bounty/ledger world props, Ruth reveal, an ending. In merged build: auto-resolved. | The climax plays itself and ends in a toast. |
| Endings | None | Ending card per Sam path × Tollmen path × town trust; epilogue lines; post-game free roam; New Game+ if Jesce wants it. | No reason to finish, no memory of what you did. |
| Side missions | None wired | 3–5 repeatable bar jobs (Last Stop chalkboard), Della's “On the Way Home” (Bible optional), scavenge contracts, workbench orders. | Nothing to do between story beats except loot. |

### 3.2 Choices and consequences

| Area | Has | Missing | Symptom today |
|---|---|---|---|
| Choice cards | Early hunter, mid Sam/Shepherds | Same card vocabulary for late arc (PR #380), explicit stakes line on each option, and a visible after-effect. | Late choices do not exist until #380 merges. |
| Consequence memory | `resolveChoice`, `pikeStance`, `samPath`, `tollPath`, trust, wanted | A choice ledger shown in pause; world changes per choice (Pike posters, checkpoint pass, Sam at the gate, council tone); endings read the ledger. | Choices change flags only. |
| Refusal paths | Fail-forward leads exist | Show them: a dead or hostile contact must change the card text and the route visibly. | Player cannot tell fail-forward from normal. |

### 3.3 Combat feel

| Area | Has | Missing | Symptom today |
|---|---|---|---|
| Melee | 7 weapons + tools with damage, range, arc, knockback, hitStop, shake (`web/weapons.js:19-141`) | On-phone readability: swing arc cue, hit-stop, hit flash, enemy wind-up telegraph, lock-on, dodge feedback, crowd control for 3+ targets. | Numbers exist; feel not tested on phone. |
| Enemies | Hallows in story fight, night ramp caps and speeds, raiders | Distinct silhouettes and sounds per kind; attack telegraph; stagger; a reason not to fight (Bible: Hallows act on instinct). | Fights are swing-spam. |
| Guns | Pistol/shotgun/rifle defs, ammo, reload, noise | Gun in normal loot, ammo economy, touch aim (assist or sticky reticle), reload clarity, reward for using a loud tool. | Guns effectively absent (§2.2 #5). |
| Health / damage | Needs bars, hazard damage toast, death screen | Damage direction, i-frames, revive clarity, fair hazard placement at story sites. | Death at the story climax from a fire hazard. |

### 3.4 Loot, reward and economy

| Area | Has | Missing | Symptom today |
|---|---|---|---|
| Loot | One-tap loot with noise radius, 13 item types, 78 loot places, 6 weapon pickups | Loot told as a small gamble: visible noise ring, expected yield, tier signal, a reason to choose a louder place. | Same tap everywhere. |
| Haul | Carry, stash, risk on death/timeout | Haul value and at-risk amount always on HUD (FUN_CORE driver 1); clear “bank it” moment. | Player cannot see what is at stake. |
| Currency | Chits (used in the toll auto-check ≥ 4) | A job worth paying for: workbench upgrades, base pieces, ammo, toll. | Chits have no visible sink. |
| Progression | Piece unlocks via resources, day ramp | A visible ladder: what day 3 unlocks, what day 6 unlocks, what the night expects. | Night gets harder, the player does not get visibly stronger. |

### 3.5 Base, night and raids

| Area | Has | Missing | Symptom today |
|---|---|---|---|
| Build | 13 pieces, 2 m grid, palette, costs, edit/repair/upgrade (`build-palette` read via hook) | Phone build mode that fits and reads; why each piece matters (door barricade vs fence vs torch vs beacon); a first-build tutorial in the yard. | Palette text-only read: works; phone layout not verified; “Move base here” pill overlaps health. |
| Night 1 | Nothing | One scripted quiet threat (a Hallow at the fence line, or knocking + scratch sounds) so the first night teaches the loop. | Night 1 is a sleep button. |
| Raids | Ramp to night 10 (16 Hallows, 4 raiders) | Player-participated defense with a readable front, breach and repair loop; a dawn report that names what held and what broke; an end to the 10-day countdown (ending or endless mode, Jesce call). | Numbers ramp; the player's role in the raid is unproven. |
| Dawn report | Exists | Show haul banked, pieces damaged, kills, resources gained. | Report exists; content not verified. |

### 3.6 Phone UI, tutorial, sound, saves, endings

| Area | Has | Missing | Symptom today |
|---|---|---|---|
| Phone layout | Paper HUD, 46–52 px targets, safe areas | Layout rules: cards never under side buttons; choices always visible; no clipped toast; no overlapping pills; type ≥ 13 px body / 18 px dialogue on cards; one primary action per card. | Findings #6–#10, #21, #22. |
| Touch controls | Touch HUD mounted on coarse pointer only (not seen) | Verified on a real iPhone: 9 slice orbs + stick is too many. Goal: ≤ 5 visible buttons in survival (Stick, Go, Use/Swing context button, Sneak, Dodge), weapon cycle on the weapon strip, Radio in pause + auto-open on new call. | Unverified; likely crowded. |
| Tutorial | 12-step guide + help card + help button | One track: story-led first day, guide hints only as nudges; controls taught once with the real button highlighted; help card reachable everywhere. | Two competing curricula (§2.2 #12). |
| Sound | SFX for shot/reload, build, hit; ambient per `docs/evidence/atmosphere_s8` | Audio as mission signal: radio squelch, Hallow knock, raid horn, build hammer, toll horn, ledger page. Music/silence rule for the story beats. | Sound is ambience, not information. |
| Save | Story + midLate survive reload [RUN·hook]; v2 profile; death is soft | Migration for every new flag; save-slot clarity; what a save keeps (wanted, choices, ledger); reset path in options. | Works today; must keep working as flags grow. |
| Endings | None | Ending cards, epilogue, post-game, optional NG+. | None. |
| Performance | Atmosphere S8 phone presets; no real-device test | Real iPhone frame budget test, thermal check, load time, first-input delay. | `docs/evidence/atmosphere_s8/README.md` says phone post preset stays low until a real iPhone test. |
| QA evidence | JS walkers, 2D canvas harnesses | Browser playtests at 390×844 with screenshots per beat; automated smoke that fails on regression of guide target, card overlap, and choice cards. | Old PASS reports are not playtests (§2.2 #18). |

---

## 4. Mission design pass

### 4.1 The mission grammar (every beat uses this)

A mission is a small promise the game makes and keeps. Each one has six parts
and is only "done" when all six are visible on a phone:

1. **Ask** — one sentence in the player's language, one verb (Go, Find, Hide,
   Build, Ask, Hold, Choose). Shown on the objective plate, not the guide.
2. **Know** — how the player learns it: a card, a radio call, a person, a
   sign, a sound. The signal must match the ask (same place name, same
   distance, true metres). One new marker at a time. A second beat may be
   visible as a locked line so the player sees there is more.
3. **Do** — 3 to 5 minutes of the game's real verbs (skate, read the place,
   loot, sneak, swing, build, talk, choose). At most one new mechanic per
   beat, taught by doing it.
4. **Fail** — every beat lists its failure modes and what happens next. No
   dead ends: kill a contact, lose the item, miss the window, and a
   fail-forward lead opens the next step (the Bible's rule: the main story is
   always finishable with all contacts dead or hostile, no money, no unique
   item). Failing costs time, haul, health or trust — never the story.
5. **Reward** — always three things: a material reward (chits, wood, cloth,
   ammo, a recipe), a capability reward (a piece, a tool, a route, a contact)
   and a story reward (a completion card with one line that says what
   changed). Toast alone is not a reward.
6. **Then** — the next ask or a clear "free roam until dusk" so the player
   knows the mission is over.

**Card standard (phone, 390×844).** One card = one idea. Body 18 px Georgia,
buttons ≥ 50 px tall, at most 3 actions, primary action orange, consequences
stated on the button when a choice is real (e.g. "Pay 4 chits", "Run —
wanted", "Leave"). Cards live above the side buttons (side rail hides while a
modal card is open). Cards never scroll their own buttons out of view: body
scrolls, buttons pin to the bottom.

**Mission scorecard.** Each beat is scored 0–2 on each line; a beat ships at
≥ 10/12: (1) ask is one verb, (2) signal names the right place and true
distance, (3) uses a real verb, (4) has a written fail-forward, (5) pays
material + capability + story reward, (6) ends with a clear next, (7) choice
is the player's, (8) phone card fits with no overlap, (9) repeatable from a
save, (10) works with all contacts dead, (11) no new asset needed, (12) a
playtest screenshot exists.

### 4.2 Early arc — E1 to E8

#### E1 — Arrival (1295, Ruth's letter, the board)

- **Ask:** "Read Ruth's letter." Then "Skate to 1205 Turner Lindsey."
- **Know:** Arrival card names Eli and the letter; one tap opens the letter;
  the crest is on the board; the brand is hidden (no card, no explanation).
- **Do:** read, push off, ride 140 m up Turner Lindsey, step on the lot.
- **Fail:** none. This beat cannot fail; it teaches.
- **Reward:** the letter stays replayable (Radio/letter); the board under the
  feet; the first lot in view; a completion card: "1205 is yours. It has no
  power and no door." Capability: the lot and the stash.
- **Then:** E8's first build step becomes the immediate ask (barricade the
  front door), which gives the player a verb before the radio speaks.
- **Today:** the arrival card and letter fire [RUN·hook]. The guide's step 3/4
  then sends the player to Lee St (§2.2 #1). The 1205 claim is step 4 of the
  guide, so the player is told the lot is far away while standing on it.
- **Fix:** story owns the objective plate; the guide hints only. The lot
  target comes from `HOME_SITE` (story_state.js:271), never from the profile
  default site.

#### E2 — The broken "help" (radio voice, outskirts)

- **Ask:** "Find the voice on the radio."
- **Know:** at half of Day 1 (~300 s) the bag radio squelches, the word **help**
  is shown large and spoken quietly, a radio card opens with a Replay button,
  and the objective plate names "Wooded outskirts west of town" with true
  distance. The word is never repeated unless replayed.
- **Do:** ride out Turner Lindsey and west (≈ 600 m walk from 1205). Along the
  way one small beat: the radio squelches again near HELP_SITE (420, −980) so
  the player learns to listen while riding.
- **Fail:** riding past or ignoring it does not lose the beat; the card can be
  replayed from Radio. If the player is far from the outskirts at dusk, the
  beat re-offers next day.
- **Reward:** the radio card stays in Radio; one loot cache at the clearing
  (2 cloth, 1 scrap); story card: "Someone is out here. The voice does not
  sound like a person."
- **Then:** E3 (a second call, two days later) is visible as a locked line
  "The voice again — Day 3" so the player knows waiting is part of it.
- **Today:** `help1` at progress ≥ 0.5 and the help card exist [RUN·hook,
  cycle 305 of 600]. The card reads well on the phone
  (`phone_help_card_390x844.png`). The second call timing is code [READ]
  (`help2` at helpDay + 2).

#### E3 — The voice again, two days later; investigate

- **Ask:** "The voice is back. Go and find it."
- **Know:** locked line on Day 1 becomes live on Day 3; the radio chip for the
  call; the plate reads "Go and find the voice".
- **Do:** ride to the clearing; one Hallow is standing at the edge, facing away,
  and does not turn unless the player gets loud (noise from loot or a swing).
  This is the first lesson that Hallows are not all enemies (Bible).
- **Fail:** get loud, the Hallow turns — fight or flee; both leave the clearing
  open next visit. Miss the window: it re-offers.
- **Reward:** the clearing is now a known place on the map; first sight of a
  Shepherd sign ("FISH THE TOWNS — the ones with power and a voice"); a trap
  note near the bait radio ("bait radio — they come back for it"); story card.
- **Then:** E4, "The voice is bait. Set a trap."
- **Today:** state `help2` → `investigate` exists (`web/story_state.js:369-373`),
  and riding to HELP_SITE opens it fail-forward [READ]. No Hallow-at-the-edge
  moment exists.

#### E4 — The trap: catch a Shepherd

- **Ask:** "Set your snare on the bait radio, then hide and wait."
- **Know:** Use at the bait radio → "Set trap"; a hiding spot is highlighted; a
  clock tick tells the player the hunter comes at a fixed hour (next dusk or
  after 60 s, whichever first).
- **Do:** place the trap (one build), hide, wait; the hunter walks in with a
  flashlight cone, checks the radio, the trap springs; the hunter is alive and
  tied. Then escort: the hunter follows Eli at a set distance. One Shepherd
  patrol on the road north makes the escort a stealth beat: wait for the
  patrol's light to pass, then move. Melee only; a gunshot brings the wrong
  company (noise = extra Hallows).
- **Fail:** hunter killed → the body carries a folded map (his handwriting)
  that still unlocks E5; trap missed → the hunter leaves a boot print and the
  trap re-arms next day; Eli dies → wake at base, the hunter is held by the
  trap until the next visit (no story loss).
- **Reward:** 6 chits, a rope coil, a flashlight; the town gate opens at night
  without wanted; story card.
- **Then:** E5, "Bring him to town."
- **Today:** trap → hunter-coming → caught → escort → town works [RUN·hook];
  no patrol and no hiding-spot cue seen. The hunter-dead and hunter-fled
  fallbacks were asked for in the gameplay plan (slice 2); I did not verify
  them in code — check before F3.

#### E5 — Interrogation: "More are coming. One week."

- **Ask:** "Make him talk." (Choice card: **Press him** — three solid hits;
  **Offer a deal** — one ration and a ride out of Rogersville.)
- **Know:** the hunter is tied in the street outside Town Hall; a small crowd
  of three town faces watches; the card names the two ways, and the hunter's
  line changes after each hit ("…silent." → "…he flinches." → "…").
- **Do:** hit him three times with timing feedback (a flinch, a held sound), or
  take the deal card. Either way he breaks: "More are coming. One week."
- **Fail:** the player walks away → the hunter is found cut loose by morning
  and a note is nailed to the door: "One week." (the deadline still starts);
  Eli dies → same note, deadline starts. The beat never blocks.
- **Reward:** the week counter appears (chip under the plate, and one loud
  banner: "ONE WEEK TO PREPARE"); +1 town trust for the deal or −1 for the
  beating (consequence now, dialogue tone later); 4 chits from the council;
  story card.
- **Then:** E6, "The week is running. Get ready." The week must do something
  at zero (see F3/F9): the Shepherds arrive as a night event, never a game
  over.
- **Today:** both paths exist (silent → beat, 3 hits → week) [RUN·hook,
  `phone_hunter_dialogue_390x844.png`]; the counter reads "ONE WEEK · 7 DAYS
  LEFT" on Day 1, deadline Day 8 [RUN·hook]; the deal offer and the trust line
  are not seen; "SHEPHERDS HERE" has no event attached [READ
  `web/story_state.js:454-466`].

#### E6 — The watcher and Nathan (Ruth's death held back)

- **Ask:** "See what is watching the house." Then "Answer Nathan on the radio."
- **Know:** at the lot after E5 a Hallow stands still at the fence line and
  watches; no health bar, no aggro ring, a low tonal hum. After the sedan runs
  or after one dusk, the radio opens Nathan, the transmitter man.
- **Do:** hold still and look (or approach slowly); the Hallow leaves at dawn
  if not provoked. Three replies to Nathan — warm, guarded, silent — all keep
  the lead; none reveals Ruth's death; Eli holds back in a short automatic line
  (`ELI_HOLDS_BACK`).
- **Fail:** attack the watcher → it fights and leaves; the beat still completes
  (the watcher card still fires). No fail state.
- **Reward:** the transmitter is marked on the map and is a radio point
  (replay calls anywhere near it); Nathan becomes a contact; story card: "He
  asked about the letter. Eli said nothing."
- **Then:** E7, "Nathan says the council wants to see the Waterloo stranger."
- **Today:** watcher card and Nathan dialogue fire [RUN·hook,
  `phone_watcher_week_390x844.png`, `phone_nathan_dialogue_390x844.png`]; the
  watcher does not chase per the plan; the three replies exist in
  `NATHAN_CHOICES`; the radio point is unverified.

#### E7 — Hallows in the street, the council, the cut generator

- **Ask:** "Hallows are in the square. Hold it with the town."
- **Know:** a horn from the Last Stop; the plate reads "Go to the town square";
  townspeople (3) run in beside Eli; a hollow count reads "3 left".
- **Do:** 3 Hallows, each dies in ~2 board hits; one swings at a townsperson
  so the player sees what protecting means; after the fight the council (named:
  May Doss, Curtis Hale, Leon Ward per the Bible) thanks Eli first; then the
  lights die with a breaker snap and the plate reads "The generator is cut."
- **Fail:** Eli goes down → wake at last bed, the town held without him, the
  council thanks him flatly, −1 town trust. A townsperson downed → they are at
  the infirmary tent for two days. The beat always completes.
- **Reward:** town trust +2 (or +1), 8 chits, a workbench recipe (torch), the
  generator is repaired with 2 scrap + 1 wood (one tap Use), lights come back;
  story card: "The Shepherds cut your power, not your water. They know where
  you live."
- **Then:** E8, "Take the lot at 1205. Get it on its own grid."
- **Today:** defend → council → power-out → power all run [RUN·hook,
  `phone_street_fight_390x844.png`]; the council is one generic stage (named
  council is a gap from the gameplay plan); Della and the council are required
  today though the Bible says optional; the camera at the town square gave a
  wall view after teleport (§2.2 #17).

#### E8 — 1205: only plot outside town, own grid

- **Ask:** "Claim 1205. Barricade the door. Put a light in the yard."
- **Know:** the lot at 1205 (154, −683) has a for-sale-style boundary, a
  front door with a broken lock, and a yard; the base panel lists Barricade,
  Campfire, Bedroll, Stash with costs.
- **Do:** claim the lot, place the barricade on the front door, place a
  campfire or bedroll, bank any haul in the stash. A first-night sky note:
  "Dark in 4 minutes."
- **Fail:** none. If the player skips the barricade, the night still plays and
  the dawn report names it ("The front door stood open all night.").
- **Reward:** the lot is Eli's (own grid, lights after one generator piece);
  stash capacity; the first "home" card; story card: "Town does not own this
  lot. Nobody else does either."
- **Then:** the mid arc opens (Sam at the ridge) on the next day or next ride.
- **Today:** `make-home` → `early-done` and the earlier build pieces work
  [RUN·hook]. But the guide still demands "Claim the white house… 3.2 km" and
  the default base site is Lee St (§2.2 #1); the "Move base here — Archives
  your current lot" pill overlaps the health bar on the lot itself (§2.2 #9).

### 4.3 Mid arc — M1 to M6 (Sam and the Shepherds)

Sam is 12, Sam's birth name is Samuel Thadberry, and he does not know Eli. The
Bible rule for the whole arc: **kinship and trust are separate beats**, Sam is
never a follower, and his outcome (stays, leaves, is handed over, dies) must
never block the main story. The load-bearing fantasy is "a little brother you
have to earn, not unlock."

#### M1 — Glimpse, tracks, hide (the first real choice)

- **Ask:** "Someone is on the ridge. Follow them."
- **Know:** a small figure in a too-big coat stands on the ridge at GLIMPSE_SITE
  (420, −980), looks at Eli, and is gone. Tracks lead to 1205. At the 1205
  door a knock, then Sam: "They said you were dead."
- **Do:** follow the tracks (two clusters on the way), then the choice card:
  **Hide him** (he sleeps in the barn; fences and torches next), **Send him
  away** (he leaves a note and comes back to the gate at M3 with the
  Shepherds), **Hand him in** (a Shepherd runner meets Eli at the highway;
  +chits, −trust, Shepherd heat drops).
- **Fail:** follow the wrong trail → the note under the 1205 door still gives
  the lead (fail-forward, exists today). Refuse to choose → Sam sleeps in the
  barn by default, flagged as "hiding". No dead end.
- **Reward:** Sam's trust 0–2 by choice; the barn opens as a room; a coat-tag
  keepsake; completion card: "He has your face. He does not have your name."
- **Then:** M2 (if hidden), or a short consequence beat (if sent/handed over)
  that still leads to the Shepherd search at M3.
- **Today:** the Sam choice card exists and is the best card in the build
  [RUN·hook, `phone_sam_choice_390x844.png`]. But the guide plate covered the
  top of the scene (§2.2 #2), the Sam figure is a prop rather than a character
  with presence [READ], and the choice's downstream effects are flags only.

#### M2 — Prepare: fences, torches, a few days

- **Ask:** "Sam is staying. Make the yard hold for a few days."
- **Know:** Sam at the door lists what he wants; the build panel highlights
  Fence, Gate, Campfire (torch point) and Barricade; a small yard counter
  reads "Fence line 2 / 6 · Light 0 / 2".
- **Do:** loot wood/cloth, build 6 fence segments and 2 light points over 2–3
  days; each night has a small probe (one Hallow or a knocking patrol) that
  tests one gap; Sam comments after each night ("The east side is open."
  "I heard it.").
- **Fail:** skip the work — the search (M3) is harder (the Shepherds walk in
  past an open gap) but still playable. The beat advances by day even if the
  player builds nothing.
- **Reward:** a visible hardened yard (the fences stay); Sam trust +1 when the
  yard reaches 6/6; ONE skill recipe (spiked fence) or 4 wood; story card.
- **Then:** M3, "They are coming to look at the house."
- **Today:** `defend` stage and `defenseChoice` exist; 6/6 fences were placed
  in my run [RUN·hook]. The yard counter, nightly probes and Sam voice lines
  are not seen.

#### M3 — The Shepherd search ("best since baby")

- **Ask:** "Three Shepherds are at the gate. Settle it."
- **Know:** three Shepherds at the 1205 gate line; one calls out: "We know the
  boy is here. Best since baby." Sam is in the yard; a radio card plays
  (`SHEPHERD_SEARCH_CARD`, `SHEPHERD_SEARCH_LINE` `web/mid_late_arcs.js:87-96`).
- **Do:** a choice card: **Hide** (stay quiet; trust +1 if the yard held, roll
  against the fence count), **Hand him over** (they take him; +chits, Shepherd
  trust, Sam gone until the ending), **Send him out** (Sam steals away on his
  own; path "sends him away"), or **Fight** (3 Shepherds, armed, wanted).
- **Fail:** fail the hide roll → a Shepherd reaches the door, one bar pull, then
  the yard holds or Eli fights; fight and lose → wake at base, the Shepherds
  have taken Sam, the arc continues on the "taken" path. Every outcome leads
  to M4.
- **Reward:** outcome recorded (`samPath`); wanted (if fought); Shepherd heat;
  story card; +1 wood per Shepherd driven off.
- **Then:** M4, "The yard still needs work." (Sam works if still here; if Sam
  is gone, the same beat is about mending the yard and handling the coat tag.)
- **Today:** the search card, 3 Shepherds and Shepherds-at-the-gate state run
  [RUN·hook, `phone_shepherd_search_390x844.png`]. Fight/hide rolls and a
  Shepherd who can be driven off are not seen.

#### M4 — Work the yard (brothers, cool)

- **Ask:** "Work the fence line with Sam."
- **Know:** Sam at the fence line doing a job badly; a prompt "Hold the post"
  when Eli is near.
- **Do:** 3 small jobs at the yard (hold/hammer/paint a post, each one input
  with timing or positioning, no new UI), short lines between them; trust
  rises slowly, not per click.
- **Fail:** walk away → the job stays open; Sam does not follow and does not
  sulk. No fail state.
- **Reward:** trust +1 at 3/3; a repaired gate piece; a Sam line that carries
  into the ending.
- **Then:** M5.
- **Today:** `brothers` stage exists with the action `work-together`
  [READ `web/mid_late_arcs.js`]. In the live run it was skipped in order (see
  the ordering note below).

#### M5 — The brand secret

- **Ask:** none (it happens); the player chooses what to say.
- **Know:** Sam sees the bull-horn brand on Eli's back while Eli changes a
  shirt or washes at the pump; a beat of silence; Sam: "I saw your back."
- **Do:** choice card: **Tell him what it is** / **Say nothing** / **Make a
  joke**. However the player answers, Sam keeps the secret from the Shepherds
  (`sam-keeps-secret`).
- **Fail:** none. The beat always fires at the yard after M4; if Sam is gone,
  it fires with Sam's coat tag instead (he saw it before he left).
- **Reward:** trust +1 if told; the secret flag; a payoff later (during the
  Shepherd search or the ending, Sam can use or betray the secret).
- **Then:** M6.
- **Today:** `secret` stage exists [READ]; in the live run it fired before
  kinship.

#### M6 — Kinship ("Samuel Thadberry")

- **Ask:** "The coat tag says Samuel Thadberry. Say it to him."
- **Know:** the coat tag (or a window note) gives the birth name; the plate
  reads "Tell Sam his name".
- **Do:** say the name, or show the tag, or just sit with him. Trust is not
  raised by this; it is tested: if trust ≥ 3, Sam accepts; if lower, he says
  "You don't know me" and still stays or leaves by the path already chosen.
- **Fail:** none; the beat records the outcome and feeds the ending card.
- **Reward:** the arc's closing card ("Samuel Thadberry. Twelve. Your brother.");
  the Sam ending line is locked in; +2 chits, the coat tag keepsake.
- **Then:** the Tollmen seals (L1) open when the player next rides Highway 72,
  or after one day, whichever is first.
- **Today:** `kinship` exists and fired in the live run; in code it comes
  **before** brothers and secret (`glimpse → sneak → hide → defend → search →
  kinship → brothers → secret → mid-done`). The Bible lists the brand secret
  (M5) before kinship (M6). **Decision:** reorder the chain to `search →
  brothers → secret → kinship → mid-done` so the reveal is the close.

### 4.4 Late arc — L1 to L6 (the Tollmen and Ruth)

Bible rule: the Tollmen are a separate, larger faction from beyond the map.
Vernon Pike remembers Eli because Eli escaped. Ruth Bell is dead before the
game starts: no rescue. The main story must be finishable if every contact is
dead, hostile, broke, or the player never took the letter.

#### L1 — Toll seals on Highway 72

- **Ask:** "New signs on Highway 72. Look at one."
- **Know:** the same stamped seal on every approach (HIGHWAY_72_WEST −224,
  −1718; HIGHWAY_72_EAST 2232, −2482), a horn from the road, a radio card.
  No conversation needed.
- **Do:** skate to one seal, Use to read it (a card: "ROAD CLOSED BY ORDER OF
  THE TOLLMEN — PAY AT REDROCK").
- **Fail:** ignore it → the checkpoint still appears at day's end and the
  council notice still posts. No dead end.
- **Reward:** checkpoint marked; a toll chit (sample); story card: "The road
  has a new owner."
- **Then:** L2.
- **Today:** `seals` stage exists and auto-advances [RUN·hook]; the props live
  in PR #380 (`lateWorld` in `web/game.js`/`web/mid_late_arcs.js`) and are not
  in the merged build.

#### L2 — Redrock checkpoint, and the council notice

- **Ask:** "Redrock checkpoint is on the highway. Pay, run, or talk your way
  through." And: "Read the notice on the Town Hall board."
- **Know:** the checkpoint at TOLL_CHECKPOINT (2255, −2680) with two Tollmen,
  a barrier, a price sign (4 chits); the council notice at the Town Hall board
  (BOUNTY_SITE 2312, −2568) asks the "Waterloo stranger" to come and speak. If
  the council is gone, the notice is still nailed there (Bible fail-forward).
- **Do:** the choice card at the barrier: **Pay 4 chits** (pass; seal on the
  board), **Run the roadblock** (wanted +1, a short chase, road open after),
  **Ally** (if town trust ≥ 4 or Relay contact: a deal, half price and a pass
  token), **Go criminal** (knock over the till: +chits, wanted +2, Tollmen
  hostile at every barrier).
- **Fail:** no money and no ally → the Run option is always there; lose the
  chase → wake at base, wanted +1, the road is still passable on foot. No dead
  end.
- **Reward:** the pass or the wanted record; the council notice opens L3/L4;
  2 chits back if allied; story card: "There is a price on the road now."
- **Then:** L3 (Pike at the roadside stop) or L4 if the stop is missed.
- **Today:** `checkpoints` auto-picks pay/run from chit count
  (`web/game.js:13797`); `run-roadblock` gave wanted 1 in my run [RUN·hook].
  PR #380 adds the choice card and the world props. The council notice is the
`council` state (auto `read-notice`, `web/game.js:13800`).

#### L3 — Vernon Pike at the roadside stop

- **Ask:** "A man at the roadside stop is calling you by name."
- **Know:** Pike at the strip stop, two heavies, a small crowd; a toll poster
  with the bull-horn mark behind him (`brand-recognized`). Move the scene off
  the hazard tile: **PIKE_SITE (2180, −2650) is the same point as POI hazard
  `h_strip_1` (fire, r 10) and `h_strip_2` (noise, r 12)** — the player took
  43 → 23 → 13 → 0 health just standing there and got the death screen
  [RUN·hook]. Pike's scene must sit outside that radius or the hazards must
  move; a story scene must never stand in a damage zone.
- **Do:** Pike publicly claims he let Eli go. Choice card: **Contradict**
  (crowd turns; wanted +1; Pike's crew hostile), **Play along** (Tollmen
  trust up; the lie follows Eli to the ending), **Leave** (no scene; the seals
  already told the story).
- **Fail:** miss the stop → the signs and the bounty carry the arc; Pike
  appears at the resolve instead. No dead end.
- **Reward:** `pikeStance` recorded; a Tollmen pass or a bruised reputation;
  story card: "He remembers the one who got out."
- **Then:** L4.
- **Today:** the state is wired (`pike-contradict | pike-play-along |
  pike-leave`, `web/mid_late_arcs.js:828-848`) but the live build always
  picked `play-along` [RUN·hook]. PR #380 adds the card and the Pike scene.
  **Blocking bug to fix with #380:** the hazard overlap above.

#### L4 — The Waterloo bounty

- **Ask:** "They pinned a bounty with your brand on it. Tear it down or use it."
- **Know:** bounty posters at the Town Hall board and checkpoints; a bull-horn
  drawing; wanted heat lines in the HUD.
- **Do:** read a poster (card: "WANTED — the Waterloo man. Bull-horn brand.
  Reward: 20 chits."), then choose: **Tear down** (reduces wanted by 1 at
  that spot), **Keep it** (nothing; the brand is on your back, not an item),
  or **Use it** (if wanted ≥ 3: a Tollman patrol will take a bribe to look
  away).
- **Fail:** do nothing → the poster stays and one bounty hunter patrol is
  added to the highway on day + 2. No story loss.
- **Reward:** `brandSeen`; a wanted drop or a patrol; story card: "They know
  your back."
- **Then:** L5 (Nathan's reply / the ledger).
- **Today:** `bounty` state and `brandSeen` exist; auto `read-bounty`
  [RUN·hook]. PR #380 adds the poster props.

#### L5 — Return Postage: Ruth's ledger

- **Ask:** "Find the Tollmen ledger at Cypress Vault."
- **Know:** Nathan gives a reply for Ruth (card; or a note if Nathan is dead,
  hostile or the letter was never taken — the ledger still means something);
  the ledger is at LEDGER_SITE (2352, −2518).
- **Do:** read the ledger: Ruth Bell's date of death is recorded **before**
  Eli arrived; the ledger shows the Tollmen charging families for deliveries
  to dead prisoners. Then the choice: **Tell Nathan** (in person, not by card;
  Eli says it in his own words), **Confront the collector**, **Tell the
  families**, **Take a cut**, or **Leave it**.
- **Fail:** Nathan gone → a letter in his transmitter shed stands in; ledger
  looted by a guard → a copy page at the checkpoint; never took Ruth's letter
  → the ledger alone still opens L6. No dead end.
- **Reward:** `ledgerFound: true`; the ledger page as a keepsake; the chosen
  branch recorded; story card: "She died before you got here. They charged her
  son for the silence."
- **Then:** L6, the resolve.
- **Today:** `resolve` accepts `read-ledger`, sets `ledgerFound`, and only
  then picks the finishing action (`web/mid_late_arcs.js:857-873`); the live
  run never read the ledger (`ledgerFound: false`) because Use auto-picked
  `tell-families` [RUN·hook]. PR #380 adds the Ruth death reveal and ledger
  card. Note: **no Ruth rescue arc, ever** (Bible).

#### L6 — Resolve, ending, and after

- **Ask:** "Decide what happens to the Tollmen in Rogersville."
- **Know:** the resolve card: **Confront Pike** / **Tell the families** /
  **Take the cut** / **Leave it**; each button names its consequence.
- **Do:** the chosen scene at the strip or ledger site (off the hazard),
  then the ending card.
- **Fail:** none — every road ends in an ending. Dying before it → wake at
  base, the card is still there.
- **Reward:** an ending card built from `samPath` × `tollPath` × town trust ×
  wanted (see F11), epilogue lines for the named characters, credits button,
  then free roam with the world in its new state; New Game+ only if Jesce
  asks for it.
- **Today:** `late-done` sets `mainDone: true` and toasts "…Eli still finishes
  the ride. Main story stays open to the end." No ending card, no epilogue
  [RUN·hook, §2.2 #15].

### 4.5 Side missions (optional, repeatable, no plot gate)

| Mission | Giver / place | Ask | Loop | Reward |
|---|---|---|---|---|
| **On the Way Home** (Bible) | Della / Last Stop chalkboard | Check the escort road before dusk; move the last patrol or leave a bed at the bar | ride the route, one choice | a child at breakfast either way; Della line; 3 chits |
| **Chalkboard jobs** | Della / Last Stop | 3 rotating jobs: clear a cache, hold a door for a night, deliver a note | 5–8 min each | chits, trust, a recipe |
| **Scrap run** | Workbench | Bring 6 scrap / 4 cloth | loot loop | a base piece or a weapon upgrade |
| **Toll-run courier** | Relay contact / radio | Carry a packet past a checkpoint | stealth ride | chits, Relay trust, a pass token |

Side missions must be optional for the main line (Bible: no required plot lead
depends on the bar or the council).

---

## 5. Full beat map (Bible beats → code state → plan milestone)

State names are from `web/story_state.js` (early) and `web/mid_late_arcs.js`
(mid, late). "Now" = merged build `802f59b7`; "+380" = lands with PR #380.

| Beat | State(s) | Trigger / place | Now | Milestone |
|---|---|---|---|---|
| E1 Arrival | `early: letter/board` | 1295; arrival card, letter, board | Card fires; guide sends 3.4 km wrong way | F1, F2 |
| E2 help 1 | `help1` | Day 1 progress ≥ 0.5 (~300 s) | Fires; phone card good | F3 |
| E3 help 2 → investigate | `help2`, `investigate` | helpDay + 2; HELP_SITE (420, −980) | Logic exists; no watcher-at-edge moment | F3 |
| E4 trap → hunter | `trap`, `hunter-coming`, `caught`, escort | HELP_SITE; melee only | Works; no patrol, no kill/fled fallback verified | F3 |
| E5 interrogation → week | `town`, `silent`, `week` | Town Hall; 3 hits or choice | Works; deal path unverified; week expiry inert | F3, F9 |
| E6 watcher + Nathan | `nathan` | 1205 fence; NATHAN_SITE | Card + dialogue fire; watcher behaviour unverified | F3 |
| E7 street fight + council + generator | `della`, `defend`, `council`, `power-out`, `power` | Town square; GENERATOR_SITE | Works; council generic; Della/council required; camera wall | F3 |
| E8 home, own grid | `home`, `early-done` | HOME_SITE 1205 (154, −683) | Works; guide + default site wrong; pill overlaps health | F1, F6 |
| M1 glimpse → sneak → hide | `glimpse`, `sneak`, `hide` | GLIMPSE_SITE; 1205 door | Choice card works | F9 |
| M2 fences, torches | `defend` | 1205 yard | Chooses; 6/6 built; no nightly probes | F6, F9 |
| M3 Shepherd search | `search` | 1205 gate; 3 Shepherds | Card + 3 Shepherds work | F9 |
| M4 work the yard | `brothers` | 1205 yard | State only | F9 |
| M5 brand secret | `secret` | 1205 | State only; fires late | F9 |
| M6 kinship | `kinship` | 1205; coat tag | State fires too early (before M4/M5) | F9 |
| Mid complete | `mid-done` | — | Works | F9 |
| L1 toll seals | `seals` | Hwy 72 west/east | Auto-advances; props in +380 | F8 |
| L2 checkpoint + council notice | `checkpoints`, `council` | TOLL_CHECKPOINT 2255, −2680; BOUNTY_SITE | Auto pay/run; notice auto | F8 (+380) |
| L3 Vernon Pike | `pike` | PIKE_SITE 2180, −2650 | Auto play-along; **site is a hazard** | F8 (+380) |
| L4 Waterloo bounty | `bounty` | Town board; checkpoints | Auto read; props in +380 | F8 (+380) |
| L5 Return Postage / ledger | `resolve` + `ledgerFound` | LEDGER_SITE 2352, −2518; Nathan | Auto tell-families; no reveal | F8 (+380) |
| L6 resolve → ending | `late-done`, `mainDone` | strip / ledger site | No ending exists | F8, F11 |
| Side: On the Way Home | none | Last Stop | Not built | F10 (optional) |
| Side: chalkboard jobs | none | Last Stop | Not built | F10 (optional) |

---

## 6. Roadmap — ordered milestones, no end date

Rules for every milestone:

- **Phone first.** The milestone is done only when it is played at 390×844 in
a browser harness with screenshots stored under `docs/evidence/fun_<milestone>/`.
- **Playtest proves it.** Source guards and logic walkers may run in CI, but
they are not the evidence. Evidence is a numbered playtest script (start
state, actions, state read-back, screenshots), run on the merged branch.
- **Small and shippable.** One milestone = one PR (or a short stack), docs and
evidence attached, phone screenshots in the PR body.
- **Never break a save.** Any new story flag is normalised in
`normalizeStoryState`/`normalizeMidLateState` and tested against a pre-change
save.
- **Keep the base.** Slices 1–5 and the atmosphere work (S1–S8) are the floor,
not the subject. Do not re-do them. PR #380 plugs in at F8.
- **Sizes** are rough: S = about a day, M = a few days, L = a week or more.
They are honest ranges, not a schedule promise.

### F0 — Truth baseline and a phone playtest rig (S)

**User-visible outcome:** none directly; every later milestone gets evidence a
stranger can re-run.

**Tasks**
- Add `docs/evidence/fun_audit/` rig (`phone_wrapper.html`) and a 
  `playtest.md` template: start state, numbered actions, state read-back,
  screenshots, "ran" vs "read".
- Add a smoke suite that fails on the known regressions: guide target not at
  `HOME_SITE`, `.sh-objective` hidden while a story stage is active, build/
  map/kit buttons overlapping an open story card (bounding-box check at
  390×844), toast clipped, side pill overlapping the health bar, late stage
  consuming a Use with no choice card.
- Replace "PASS" language in `docs/qa-log.md` with dated, evidence-linked
  entries; mark slice 1–4 harness pages as logic drawings, not renders.
- Record the live Pages SHA in the log when a smoke run happens.

**Evidence:** smoke suite output; a re-run of the §2.1 run log with the rig;
updated `docs/qa-log.md`.

**Depends on:** nothing.

### F1 — The first ten minutes (L)

**User-visible outcome:** a new player on a phone reads Ruth's letter, rides
140 m, claims 1205 and builds one thing in the first 10 minutes, guided by
one plate that tells the truth.

**Tasks**
- One objective authority: while a story stage is active, the story owns the
  plate (`.sh-objective` on, guide plate off); the guide becomes a hint chip
  ("Try the cache by the drive") that never shows a competing distance.
- Home site fix: `HOME_SITE` (1205, `turner-1205-white-house`) is the claim
  target; the profile default `lee-st-house` may stay as a legacy base, but
  the guide/story must never resolve the home from it. Check
  `survival_save.js:327,350,403` and `guided_start.js:361-394`.
- Re-order the first day: arrival card → letter → board → 1205 claim →
  barricade → radio "help". Move the three sedan parts after the first night
  (they are optional content, not the opening).
- Letter card: body scrolls inside a panel that fits 844 px with the action
  pinned and visible; test with the longest letter.
- Fix the left-clipped toast and the arrival card height.
- Pause the clock during modal cards (letter, arrival) so reading is not
  punished.

**Evidence (playtest):** fresh profile at 390×844, no hooks: screenshots at
0:00 title, 0:30 board, 1:30 letter, 3:00 plate + true distance, 5:00 first
loot + haul, 7:00 1205 claim, 9:00 barricade + first night card; state dump of
timers and targets; 5 tester notes against the §1.2 table.

**Depends on:** F0.

**Fixes:** §2.2 #1, #2, #7, #10, #12, #22.

### F2 — Mission framework (L)

**User-visible outcome:** every beat shows an ask, a completion card with a
reward, and a clear next; the player can open a journal on the phone and see
where they are in the story and what they chose.

**Tasks**
- A `Mission` shape used by early, mid and late: `{id, beat, ask, signal,
  steps[], failForward[], reward{material, capability, story}, next}`; a
  single `missionHud()` writer for the plate (ask + one step + true distance).
- Completion card component: title, one line, reward row (icons + counts),
  1–2 buttons (Continue, Later).
- Journal/objectives page on the phone (from Pause or Map): active ask, 3
  recent beats, choice ledger (what I chose, in my words).
- Reward plumbing: chits, items, recipes and trust granted in one call, shown
  in the completion card, persisted in the story save.
- Fail-forward text: when a lead opened because a contact was dead/hostile/
  missing, the signal names it ("A note nailed to the door" not "Talk to
  Della").
- Data file `data/game/missions.json` (or equivalent) so beats are data, not
  code branches.

**Evidence (playtest):** walk E1–E5 with the rig; screenshots of plate, card,
completion card, journal; state read-back showing rewards and ledger;
all-contacts-dead walker run in browser.

**Depends on:** F1.

### F3 — Early arc mission pass (E1–E8) (L)

**User-visible outcome:** E1–E8 play as missions, not cards between
teleports: the voice is heard, the trap is set and waited on, the hunter is
escorted, the interrogation is a scene, the watcher watches, the street fight
is defended with the town, the generator is cut and fixed, and 1205 is home.

**Tasks**
- E2: "help" as word + quiet voice + squelch; replay in Radio; second call on
  Day 3 shown as a locked line from Day 1.
- E3: Hallow at the clearing edge, does not turn unless the player is loud;
  Shepherd sign and bait-radio note as readable props.
- E4: trap prop, hiding spot cue, hunter entry with flashlight cone, escort
  follow + one patrol on the road; hunter-dead and hunter-fled fail-forwards
  (verify what `story_state.js` already has, add what is missing).
- E5: the hunter speaks after each hit; add the deal path or drop it (Jesce
  call D4); trust move; week banner.
- E6: watcher rig + hum; no aggro ring; leaves at dawn; Nathan radio opens by
  condition, not by a single state string; named replies kept.
- E7: named council (May Doss, Curtis Hale, Leon Ward); Della and council
  optional for the main line (Bible); hollow counter and townsfolk health
  read; generator repair one tap with cost; camera collision check at the
  square.
- E8: direct the first build (barricade + one light) in the yard with the
  build button highlighted once.

**Evidence (playtest):** full E1–E8 in the phone rig with screenshots per
beat (>= 2 per beat), state dumps, and a fail-forward run (hunter killed,
council missed, cache skipped before first night).

**Depends on:** F1, F2.

### F4 — Combat, weapons and guns (L)

**User-visible outcome:** a fight on a phone reads: you see the wind-up, your
swing lands with weight, a hit knocks the target back, you can dodge, and by
day 3 you can own and fire a pistol without digging.

**Tasks**
- Loot table: include pistol (first days, one per run), shotgun (later days),
  rifle (rare or raider drop), with ammo; keep tools in the world too. Change
  `spawnLoot` count call in `game.js:14778` or `LOOT_ITEM_ORDER`
  (`weapons.js:278-290`).
- Touch aim: a soft lock (nearest target in a 25° cone within 14 m) and
a   visible reticle for guns; a reachable reload on a phone (the survival slice
  rail sets `#rsw-reload { display: none }` in `web/touch_hud.js`; verify how a
  gun is reloaded on touch and fix it).
- Melee feel: swing arc cue (one short arc line), hit-stop and hit flash
  already exist as numbers (`weapons.js:19-141`) — verify they read at 2× phone
  scale; add enemy wind-up (0.45 s hold + colour/pose) and player dodge
  i-frames.
- Enemy kinds: Hallow (slow, grabs, stops at noise), raider (keeps distance,
  has a gun), Shepherd (armed patrol); silhouettes and a sound each.
- Damage feedback: red edge flash from the hit direction; health number
  readable; "down" state 2 s before the death card.

**Evidence (playtest):** 5 scripted phone fights (1/2/3 Hallows, 1 raider,
1 Shepherd), each screenshotted at wind-up/hit/down; a gun run from pistol
pickup to reload; input latency note; 3 tester notes on "did it feel like a
hit".

**Depends on:** F2.

### F5 — Loot, haul and economy (M)

**User-visible outcome:** every loot stop is a small gamble the player can
read, and the haul is a number you can see at risk against the clock.

**Tasks**
- Haul panel next to the clock: carried count, at-risk amount, "banked"
  flash on stash.
- Loot places get a tier and a noise ring the player can read before tapping
  (quiet, loud, very loud); a "what you might find" hint by place type.
- Chits get a visible sink: workbench upgrades, ammo, base pieces, toll. Show
  prices where the spend happens.
- First-hour economy curve: enough wood/cloth for one door barricade and one
  light in the first night without a guide; test it with a fresh save.

**Evidence (playtest):** 10-minute loot run at 390×844: 3 places of different
noise, haul panel, stash, spend at workbench; screenshots + numbers.

**Depends on:** F1.

### F6 — Base building and holding the yard (L)

**User-visible outcome:** building on a phone is clean and fast, each piece
has a reason the player can name, and a raid tests the yard the player built.

**Tasks**
- Phone build mode: palette fits 390×844; icons + costs; selected piece
  description in one line; rotate/place with the thumb; 46 px minimum targets;
  "Done" reachable.
- Two-step first build in the E8/E1 yard (barricade door, then light) with the
  real Build button highlighted once.
- Piece roles made visible in the palette (Door: slows them; Fence: stops
  them; Light: they fear it; Beacon: draws them; Stash: safe haul).
- Yard status line while at the lot: fence count, lights, door condition.
- Remove/relocate the "Move base here — Archives your current lot" pill from
  the health bar; move it to the pause panel; never show it when already on
  the home lot.
- Repair loop: a piece at 0 shows a one-tap Repair with cost; the dawn report
  lists damaged pieces.

**Evidence (playtest):** phone build session: 6 fences, gate, campfire,
barricade, one repair after a scripted breach; screenshots before/after; a
raid at night 4 that visibly stops at the fence and at the barricade.

**Depends on:** F1 (layout), F5 (costs).

### F7 — Night, raids and the ten days (L)

**User-visible outcome:** the first night has one readable scare and a defense
that matters; nights 2–10 escalate with a purpose; day 10 pays off or the
runner-up mode opens; raids are scenes the player plays, not numbers.

**Tasks**
- Night 1 (Jesce call D1): either keep it quiet and put the teaching in the
dusk (a Hallow at the fence line that leaves if the yard is lit), or one
  slow Hallow that bumps the barricade and leaves. Must be winnable by a fresh
  player.
- Week deadline at zero does something visible (the Shepherd arrival night),
  never a game over (`story_state.js:454-466`).
- Raid feel: arrival sound, front line readable, breach + repair, player kills
  counted, estate damage visible at dawn.
- Dawn report tells the story in three lines: what held, what broke, what it
  cost; plus resources banked.
- Day 10 end: choose (Jesce call D2): a "homestead" ending card or endless
  mode after day 10 with the night table held; either way the story ending
  stays the story ending. Remove the old night-10 finale from any doc copy
  that still implies it.
- Fix stale day-length notes everywhere (Day 1 600 s, then 660/720/780/840).

**Evidence (playtest):** night 1, 3, 4 and a scripted night 10 at the phone
rig: dusk warning, raid start, breach, repair, dawn report; screenshots and
state dumps; one fresh-player note per night.

**Depends on:** F4, F6.

### F8 — Merge PR #380 and make the Tollmen a mission (L)

**User-visible outcome:** Tollmen arrive visibly: seals on Highway 72, a
Redrock checkpoint where the player chooses, Pike at the stop, bounty posters,
Ruth's ledger and death reveal, and a resolve that ends the story on the
player's choice.

**Plug-in point for PR #380** (head `a86ae8f8`, not merged): #380 adds the
slice-5 world props, the late choice cards (`openLateChoiceCard`), the Ruth
death reveal, the ledger card, `lateWorld` and `trySamAttackedByRaid`.

**Tasks**
1. Merge #380 into the base branch after F0–F2 so the card and mission
   components exist to plug into.
2. **Kill the auto-picks:** remove the `{ anywhere: true }` path and the
   `pay-toll` / `pike-play-along` / `tell-families` defaults in
   `web/game.js:13787-13804`; every late Use must open a card or need the
   player at the site (`mid_late_arcs.js:828,857` must stop accepting
   `ctx.anywhere` for a real choice).
3. **Move the scene off the hazard:** PIKE_SITE (2180, −2650) equals POI
   2180, −2650 with `h_strip_1` (fire, r 10) and `h_strip_2` (noise, r 12)
   (`data/game/pois.json:104-110`, `mid_late_arcs.js:98`). Move the scene to
   the storefront edge outside both radii, or move the hazards. Add a smoke
   check: no story site within any hazard radius.
4. Wire L2–L6 as missions (ask, signal, fail-forward, reward, next); ledger
   read is a real step; tell-Nathan is a scene; all roads end in L6.
5. Fail-forward checks: Nathan dead, council gone, no letter, no chits, Sam
   gone, wanted 5.

**Evidence (playtest):** L1–L6 in the phone rig without `{anywhere:true}`:
screenshots of each card with all buttons visible, the seal prop, the Pike
scene taken with **no health lost**, the ledger card, the Ruth reveal, and
the ending card. State dump per choice (4 resolve branches). A negative run:
standing at PIKE_SITE for 30 s loses no health.

**Depends on:** F2, F3 (cards), F4 (wanted/combat), #380 merged.

### F9 — Sam arc mission pass (M1–M6) (L)

**User-visible outcome:** Sam is a person in the yard: he arrives, he is
hard to earn, he keeps the secret, and he says his own name only when it is
earned.

**Tasks**
- Sam actor on screen in every mid stage at 1205 and on the ridge; a place
  for him in the barn; posture and clip per stage (`web/story_actors.js`).
- Re-order the chain to the Bible: `glimpse → sneak → hide → defend → search →
  brothers → secret → kinship → mid-done`. Migrate old saves (any save at
  `kinship` goes to `brothers`; at `brothers` goes to `secret`).
- M2 nightly probes and the yard counter; M3 hide roll tied to fence count,
  fight/win/lose outcomes, "taken" path; M4 three small yard jobs; M5 brand
  scene and choice; M6 kinship tested by trust, not given.
- Trust and outcome visible in the journal (not as a number in the HUD): Sam's
  last line, the coat tag, the state of his room.
- Sam never follows the player; no companion control. (Bible rule.)

**Evidence (playtest):** M1–M6 in the phone rig for three paths: hide+trust,
handed over, sent away; screenshots of Sam at the ridge, door, fence line,
search, yard job, brand, kinship; trust at each step; state dumps.

**Depends on:** F2, F6.

### F10 — Choices, consequences and side missions (L)

**User-visible outcome:** the player's choices come back, visibly: streets,
people and prices change, and the journal remembers.

**Tasks**
- Choice ledger in the save: every choice id, label, day, and the two places
  it pays off.
- Visible consequence hooks: checkpoint pass/lock, Pike posters and a
  Pike/Pike crew presence, council tone, Sam's last line, wanted heat, a
  locked or opened side job.
- Side missions: Della's "On the Way Home", 3 rotating chalkboard jobs, a
  scrap run and a courier run; all driven by the same mission shape.
- All-contacts-dead walker extended to early + mid + late with combined
  failures (Bible rule) and run in the browser rig, not only in node.

**Evidence (playtest):** two runs from the same save that diverge at M1 and
L3; screenshots of each consequence in the world; journal screens; a
combined-failure browser run (every contact dead, 0 chits, no letter, Sam
gone) that still reaches the ending.

**Depends on:** F8, F9.

### F11 — Endings, epilogue and after (M)

**User-visible outcome:** finishing feels like finishing: a card built from
what the player chose, an epilogue for the people they lived with, credits,
then free roam.

**Tasks**
- Ending resolver: `samPath` × `tollPath` × town trust × wanted × ledger ->
  ending card (title, 5–8 lines, a "what you did" list from the ledger) +
  epilogue lines for Sam, Nathan, Della, Pike, the lot.
- Save after ending: post-game save flag, free roam keeps the world state;
  new game resets story only (Jesce call D3 for New Game+).
- Credits and a "Return to the lot" button; the Radio plays the last call.

**Evidence (playtest):** 4 divergent endings reached by state setup +
the last beat played, at 390×844; screenshots of each ending card and
epilogue; reload after ending shows post-game state.

**Depends on:** F8, F9, F10.

### F12 — One tutorial, one voice (M)

**User-visible outcome:** a new player is taught by the story they are
playing; the guide only nudges; help is always one tap away.

**Tasks**
- Fold the 12-step guide into the story/mission plate; keep the guide only
  for free roam after the early arc (or drop it — Jesce call D5).
- Teach controls by showing the real on-screen button once per control
  (stick, Go, Use/Swing, Sneak, Dodge, Build) with a 1.5 s highlight, not a
  tutorial page.
- Goal-first help card: "What am I meant to do?" answers with the current ask
  in one line (the help card exists; make it read the mission).
- Options: left-handed, stick size, haptics off, reduced motion, text size.

**Evidence (playtest):** fresh profile, 10 minutes, no external help; the 5
§1.2 pass conditions marked pass/fail with notes and screenshots; one
first-time tester recording (with consent) or a written observation sheet.

**Depends on:** F1, F2.

### F13 — Phone UI overhaul at 390×844 (L)

**User-visible outcome:** nothing on the phone ever sits on top of anything
else; every card's buttons are visible without scrolling; text is readable
in sunlight-sized type; the screen has room to breathe.

**Tasks**
- A z-index and "modal" rule: when a card is open, the side rail (Build,
  Map, Kit), weapon badge, haul pill and toast move out of its way. Side
  buttons never overlap an in-HUD card. (Fixes §2.2 #6.)
- Card layout: body scrolls, buttons pin to the bottom; max 3 actions; at
  390×844 every action is visible with no inner scroll (arrival, letter,
  radio, hunter, Nathan, council, Sam, search, late cards). (Fixes #7, #8.)
- Type scale: dialogue 18 px, body min 15 px, labels min 12 px, no
  truncation of the objective plate: allow two lines or shorten strings
  ("Ride to 1205" not "Ride to the white house at 1205"). (Fixes #21.)
- Toast: centered inside safe width, two lines max, never clipped (#10).
- Remove the "Move base here" pill from over the health bar; move it to
  pause (#9).
- Top band budget: resource strip, clock, objective, week chip; no overlaps
  at 390×844 and 360×780; test with notch safe areas.
- Touch HUD budget on real iPhone (with coarse pointer): stick + Go/
  Ollie-like primary + one context Use/Swing + Sneak + Dodge visible; Cycle
  and Reload on the weapon strip; Radio in pause and auto-open on a new
  call. Target: no more than 5 orbs on screen in survival. Prove with a real
  device screenshot.
- Map and Kit screens on the phone: one screen each, readable at a thumb,
  no overlap with the minimap.

**Evidence:** screenshots at 390×844 and 360×780 of every card type and
HUD state, plus a bounding-box overlap check in the smoke suite; real iPhone
screenshot with coarse pointer touch HUD.

**Depends on:** F1; can run beside F2–F11.

### F14 — Sound that carries information (M)

**User-visible outcome:** the player hears the mission before reading it: a
radio squelch means new, a Hallow knock means at the fence, a raid horn
means get home, a hammer means done.

**Tasks**
- Event map: mission open, mission done, radio new/old, help voice, trap
  spring, chase, raid horn, breach, dawn, toll horn, ledger page, ending.
- Mix: phone speaker pass; duck ambience under cards; haptics for hit and
  breach (with off switch).
- Reuse the existing SFX pack where possible; list new sounds in the PR.

**Evidence:** a sound log from a playtest (event + time + clip), phone
speaker note, haptics on/off test.

**Depends on:** F3, F8.

### F15 — Progression, pacing and content fill (L)

**User-visible outcome:** each day of the ten offers one new thing — a piece,
weapon, job, person or place — and the player can feel themselves getting
stronger while the nights get harder.

**Tasks**
- Unlock table by day: piece recipes, weapon spawns, a side job, a night
  event; published in `docs/design/` and on the journal page.
- Goal-first day summary on waking (three lines: last night, today's ask,
  dark in X min).
- Fill the map's dead time: 3–4 small discoveries along Turner Lindsey and
  the strip (a note, a cache with a story, a safe yard, a view) that reward
  the board.
- Difficulty check: a fresh player can hold night 1–3 with a barricade and
  one blade; night 4–7 needs a fence and a plan; night 8–10 needs a prepared
  yard. Numbers may change; write the measured result.

**Evidence:** a 10-day playtest (or a scripted day-step run with screenshots
per day), unlock table checked against state, notes on each day's new thing.

**Depends on:** F4–F7.

### F16 — Real-device, performance and release polish (L)

**User-visible outcome:** it runs on an iPhone at a steady frame rate, loads
fast, survives backgrounding, and does not burn the battery or the hand.

**Tasks**
- Real iPhone test: FPS, frame time, thermal after 15 minutes, first-input
  delay, load time, splash, background/foreground save, rotation lock.
- Phone post preset decision based on the real test (S8 left it low).
- Save migration audit for every new flag; corrupt-save recovery; reset.
- Accessibility: type size, contrast on paper plates, reduced motion,
  haptics off, one-handed layout.
- Final "fun gate” re-run of §1.1–1.4 with 5 fresh testers.

**Evidence:** device log + screen recording/screenshots, perf numbers, the
fun-gate sheet with 5 tester rows.

**Depends on:** all above.

---

## 7. Order at a glance

```
F0 truth baseline -> F1 first ten minutes -> F2 mission framework -> F3 early arc
                                              \-> F4 combat/guns -> F5 loot/economy
                                              \-> F6 base/yard -> F7 nights & 10 days
F2 + F3 + F4 -> [merge PR #380] -> F8 Tollmen (L1-L6)
F2 + F6 -> F9 Sam (M1-M6)
F8 + F9 -> F10 choices & side missions -> F11 endings
F1 + F2 -> F12 tutorial      F1 -> F13 phone UI (parallel)
F3 + F8 -> F14 sound         F4-F7 -> F15 pacing/content
all -> F16 real device + fun gate
```

**Why this order.** The build's biggest lie is the first ten minutes (F1),
and the second is that missions are invisible as missions (F2). Fix those
two before adding a single new beat. Then make the beats that already exist
play well (F3, F8, F9). Then make what the player does with them feed back
(F4–F7, F10–F11). Phone layout runs in parallel from F1 because every phone
finding in §2.2 blocks the evidence of everything else.

**What "done" means for this plan.** Not a date. Each milestone's evidence
folder exists, the smoke suite passes, the phone screenshots are in the PR,
and the relevant §1 test is marked pass. The plan is finished when §1.1–1.4
all pass with 5 fresh testers on a real iPhone and the §2.2 table has no S1
or S2 row open.

---

## 8. What to cut or simplify (without losing the fun)

| Cut / simplify | Where it lives now | Replacement | Why it is safe |
|---|---|---|---|
| The three sedan parts on Day 1 | `guided_start.js:26-29` | Optional Day 2+ side beat ("the sedan at 1295") | The story never uses the sedan; it delays the first night and the radio. |
| The 12-step guide as a second objective system | `guided_start.js:20-33` | Hint chips inside the mission plate; guide only in free roam | Removes the competing target (§2.2 #1, #2). |
| Separate Lee St base default | `survival_save.js:327,350,403` | 1205 is the only home (Bible E8: "only plot out town"); keep Lee St as a legacy/forward stash | One home = one true distance. |
| "Move base here" pill on the HUD | base pill in survival HUD | Pause-panel button only | It overlaps health and means nothing on the home lot. |
| Six+ slice orbs on the phone touch HUD | `touch_hud.js:253-283` | Stick + Go + one context button + Sneak + Dodge; Cycle/Reload on the weapon strip; Radio in pause + auto-open | Fewer, larger targets; same verbs. |
| Hunter deal path (E5) if it needs new systems | not built | Keep beat-3-hits + silent; a trust line only | The beat works with one path; add the deal only if F3 has room. |
| Redrock "ally" and "go criminal" sub-branches | L2 in the plan | Ship pay / run / leave first; ally and criminal in F10 | Keeps the choice real with 3 options; the other two become consequences later. |
| Night-10 finale idea from old docs | `STORY_PLOT_DIAGRAM.md` | Story ending comes from L6; day 10 is an ending or endless mode (Jesce D2) | Old finale contradicts the Bible's human-scale ending. |
| Juno, Courier, Remnant, Spokes, Choir, Signal/Homestead endings, story gates on car/SUV/key/gate | old `STORY_PLOT_DIAGRAM.md`, `MISSIONS.md` | Already superseded by `BIBLE_GAMEPLAY_PLAN.md` §1/§4; mark the old files "superseded" at the top | Stops agents building from stale docs. |
| Separate Old Gym/school-mast radio site debate | old lore | Follow the Bible: transmitter beside Town Hall is where Nathan is (`NATHAN_SITE`); no new site in this plan | Jesce call D6 if he wants the mast elsewhere. |
| New character art, new map area, Waterloo return | not in scope | Reuse `web/story_actors.js` rig and existing POIs | Bible map constraint: do not enlarge the map. |
| Back-seat collectibles / lore dumps | none | One-paragraph notes at most, tied to a place | Keeps the world quiet and the story front. |

**Not cut:** the ten FUN_CORE drivers, the phone paper HUD language, the
loot-noise rule, the base piece set, melee and guns, the survival save, the
death card, the dawn report, the weather, free skate, and the whole S1–S8
atmosphere stack.

---

## 9. Decision log

### 9.1 Calls I made (Buffy) — these are the plan's defaults

| # | Decision | Reason |
|---|---|---|
| B1 | Story owns the objective plate; the guide is demoted to hints. | Two competing targets caused the worst finding (§2.2 #1, #2). |
| B2 | 1205 (`HOME_SITE`) is the only home lot; Lee St stays only as a legacy/forward stash. | Bible E8: 1205 is the only plot; the profile default sent the player 3.4 km. |
| B3 | PR #380 merges after F2/F3 and before any late-arc work; the auto-picks in `game.js:13787-13804` and `ctx.anywhere` in `mid_late_arcs.js:828,857` must go. | A choice the player does not make is not a choice; the brief asks whether choices matter. |
| B4 | PIKE_SITE must move out of the `h_strip_1`/`h_strip_2` hazard (or the hazards move), and a smoke check forbids any story site inside a hazard radius. | Standing at the story's climax kills the player (§2.2 #4). |
| B5 | Sam's arc is re-ordered to the Bible: search → brothers → secret → kinship. | Bible lists the brand secret before kinship; kinship is the close. |
| B6 | Guns enter the normal loot table; pistol is reachable in the first days; touch aim gets a soft lock. | Guns exist as code but never appear in play (§2.2 #5). |
| B7 | Night 1 gets one small readable event (a Hallow at the fence line, or a dusk warning + knock). | Night 1 as a sleep button teaches nothing (§2.2 #13). |
| B8 | The week counter at zero triggers a night event, never a game over. | The HUD promises "SHEPHERDS HERE"; the Bible says no fail state. |
| B9 | One card = one idea; buttons pinned, never scrolled out of view; side rail hides under modals. | Phone findings #6–#8. |
| B10 | Touch HUD cut to ≤ 5 visible orbs in survival; Radio moves to pause + auto-open on a new call. | 9 orbs + stick on one thumb screen is too many (read from CSS, to be proven on device). |
| B11 | Evidence = browser playtest at 390×844 + screenshots; walkers stay as CI, never as the proof. | Old PASS pages were drawings and guards and missed every S1/S2 finding. |
| B12 | No new map area, no Waterloo return, no Ruth rescue, no cosmic explanation. | Bible rules. |
| B13 | The sedan parts move after the first night; the car stays optional. | It competes with the opening and the story never uses it. |
| B14 | Day lengths documented as they are in code (600/660/720/780/840 s), and the old 240 s note is marked stale. | Pacing tests must use real numbers. |

### 9.2 Questions for Jesce (with my recommended default)

| # | Question | My recommendation |
|---|---|---|
| D1 | **Night 1:** quiet (current `night_ramp.js:31`) or one small Hallow scare? | One small readable Hallow at the fence line that leaves if the yard is lit; keeps the tension promise without a first-night loss. |
| D2 | **Day 10:** a "homestead" ending card at day 10, or endless mode after the ramp tops out? And does the story ending (L6) end the run or return to free roam? | Story ending at L6 returns to free roam; day 10 gives a homestead card; no forced stop. |
| D3 | **New Game+ or a second run:** one 10-day run with a fresh save, or NG+ that keeps recipes and raises the nights? | No NG+ for now; a clean New Game resets story only. Revisit after F11. |
| D4 | **E5 hunter:** keep the beat-3-hits path only, or add the deal path? | Add the deal only if F3 has room; the trust hit/boost is worth more than the extra path. |
| D5 | **The guided start:** fold it into the story (hints only), or keep a separate free-roam guide after E8? | Hints only in the early arc; a free-roam guide after E8. |
| D6 | **The transmitter / mast site:** keep Nathan at the Town Hall transmitter (`NATHAN_SITE`) or move the story to a school mast / Old Gym site? | Keep the Town Hall transmitter; no new site before F11. |
| D7 | **Ruth's date of death and how Nathan learns it:** told by Eli in person always, or can a note/card carry it? | In person if Nathan is reachable; a note in his shed only when he is dead or hostile. |
| D8 | **Pike's fate and the Tollmen after L6:** do they stay on the highway, leave, or hold Redrock? | Stay as a reduced checkpoint; pass/lock follows the resolve choice. |
| D9 | **Sam's outcome list:** stays, leaves, handed over, taken, dead — are all five canon for the ending resolver? | Yes, five outcomes; none blocks L6. |
| D10 | **Ally and criminal branches at Redrock (L2):** ship with F8 or defer to F10? | Defer to F10; pay / run / leave at F8. |
| D11 | **Chits:** name and backing are open in the Bible. Keep "chits" as the shown name? | Keep "chits". |
| D12 | **Phone post preset:** keep the S8 low preset until the F16 real-iPhone test, or push visuals on phone sooner? | Keep the low preset until F16; no eyes-on claim before that. |
| D13 | **How long is a "week" in the story:** 7 game days, or 7 real nights? | 7 game days (already `WEEK_DAYS = 7`, `story_state.js:309`); the counter already counts days. |
| D14 | **What happens at "SHEPHERDS HERE" if the mid arc has not opened:** force the Sam/search arc, or let the next day trigger it? | The week expiry triggers the Shepherd arrival night, which opens M3 (search) even without M1–M2; the arc then fails forward. |

---

## 10. Appendix — evidence index and how this audit was done

### 10.1 Screenshots (all under `docs/evidence/fun_audit/`)

| File | What it shows |
|---|---|
| `live_title_desktop.png`, `live_after_begin.png` | Live GitHub Pages title and first frame (desktop viewport). |
| `live_arrival_card.png`, `live_letter.png` | Arrival card and Ruth's letter on the live build. |
| `phone_title_390x844.png` | Title at 390×844. |
| `phone_arrival_top_390x844.png`, `phone_arrival_bottom_390x844.png` | Arrival card taller than 844 px; top and bottom of the same card. |
| `phone_letter_390x844.png` | Letter card cut off at the bottom; side buttons over the paper; no close control visible. |
| `phone_help_card_390x844.png` | The "help" card at mid-day 1. |
| `phone_step2_cache_390x844.png` | First cache: guide reads "RIDE TO THE … Step 3 of 12 · 3.4 km"; toast clipped left ("ound 2 cloth"). |
| `phone_hunter_dialogue_390x844.png` | Hunter interrogation card; side buttons over the right edge. |
| `phone_watcher_week_390x844.png` | Watcher/radio card over the week chip; guide plate shows the guide, not the beat. |
| `phone_nathan_dialogue_390x844.png` | Nathan dialogue card; overlap and fold. |
| `phone_street_fight_390x844.png` | Hallow street fight at the phone size; guide plate still on. |
| `phone_council_dialogue_390x844.png` | Council card: only choice 1 visible; 2, 3 and Walk away below the fold. |
| `phone_sam_choice_390x844.png` | Sam choice card; side buttons and "Move base here" pill overlap. |
| `phone_shepherd_search_390x844.png` | Shepherd search card; guide plate on; base pill on health bar. |
| `phone_death_day3_hazard_390x844.png` | Death screen after standing at PIKE_SITE in the hazard (Day 3, 2 cloth lost, 1 wood lost, half health, base wake). |
| `phone_after_wake_base_390x844.png` | Woken at 1205: guide says "CLAIM THE W… Step 4 of 12 · 3.2 km"; "Build in survival only at your site"; "Move base here" pill over the health bar. |
| `phone_wrapper.html` | The 390×844 same-origin iframe wrapper used for the phone runs. |

### 10.2 What I ran and what I only read

**Ran in the browser (live URL or local HEAD `802f59b7`):** title, begin, arrival
card, letter, board, first cache, help card timing, trap and hunter,
interrogation to week, watcher card, Nathan dialogue, street fight, council
and generator, 1205 make-home, mid arc through Shepherd search, late arc to
`late-done`, save/reload, death at PIKE_SITE, wake at base, `pickupList()`, the
build palette text via `toggleBuild` (panel text read; layout not screenshotted
from a clean state).

**Read only (not played):** `web/story_state.js`, `web/mid_late_arcs.js`,
`web/guided_start.js`, the story/HUD blocks of `web/game.js`, `web/night_ramp.js`,
`web/day_cycle.js`, `web/weapons.js`, `web/touch_hud.js`, `web/survival_hud.js`,
`web/survival_save.js`, `index.html`, `data/game/pois.json`, `data/game/base_sites.json`,
`tests/js/story_slice*_test.mjs`, `tests/js/mid_late_arcs_test.mjs`,
`docs/evidence/story_slice4/harness.html`, `docs/evidence/atmosphere_s8/README.md`,
`docs/design/FUN_CORE.md`, `docs/design/BIBLE_GAMEPLAY_PLAN.md`, both attached
Bible documents, and the PR #380 branch diff summary (`feat/story-slice-5-tollmen`,
`a86ae8f8`, merge-base `958b22b1`).

**Not run:** natural-timing riding (3.4 km), unassisted combat, a full Day 1
clock, night 4 raid, day 10, a real iPhone, Safari, coarse-pointer touch HUD,
the live GitHub Pages SHA, and anything on PR #380's branch.

### 10.3 Skills used for this work

- **pstack-agent-direction** — plan before code, parallel slices with owned
  files, adversarial checks, proof by running, plain writing, decision log.
- **gamedev-craft-audit** — current-state assessment, gap list, prioritized
  roadmap, evidence over claims.
- **gamedev-craft-director** — milestone ordering, what to integrate next,
  what to cut, the decision log for Jesce.
- **gamedev-craft-feedback** — hit-stop, tell, hit feedback, low-resource
  warnings, reduced effects; combat and threat readability tasks.
- **gamedev-craft-visual-readability** — HUD budget at play scale, lighting and
  colour meaning, HUD scale at 390×844.
- **game-feel** — trauma shake, hit-stop, eased tweens, squash and stretch,
  knockback; melee/gun feel tasks in F4.
- **game-ui-ux** — HUD and menu flow across screens, readable cards, safe
  areas, controller/touch navigation, event-driven HUD.
- **level-design** — player metrics, key/soft-lock checks, pacing; the story
  sites, hazard overlap and fail-forward checks.

### 10.4 How to re-run the phone audit

1. `python3 -m http.server 3019 --bind 0.0.0.0` at the repo root.
2. Open `docs/evidence/fun_audit/phone_wrapper.html` through the preview or
   browser session (same origin as the server; a direct IDE-preview URL without
   the session ticket gives 401).
3. In the page, use `document.getElementById('frame').contentWindow.__rsw` for
   state, and `debugSlice.teleport(x, y)` to reach story sites.
4. Remember: this wrapper has a fine pointer, so the touch HUD does not mount.
   For the real touch HUD use a coarse-pointer device or emulator.

**End of plan.** Next step: approve D1–D14 and start F0.

