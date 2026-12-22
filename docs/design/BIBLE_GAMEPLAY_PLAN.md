# Bible gameplay plan — one build plan for Rogersville: After the Quiet

Status: **design only.** This document changes no game code, no models and no
data. Written 2026-12-21 for owner jesce. Branch `docs/bible-gameplay-plan`.
Base `feat/rogersville-skate-world` at `7b803009`.

Skills used: **pstack-agent-direction** (one plan, sliced build order, labels
on claims, short reports, owner-only decisions), **game-ui-ux** (phone HUD,
safe area, tap targets, contrast, event-driven cards), **level-design** (beat
pacing, route markers, fallback routes, soft-lock checks).

Read first (evidence at `7b803009`): the attached canon copy
`STORY_BIBLE_FULL.md` (Story-Bible-11 ordered beats and Story-Bible-10 full
copy), `docs/design/FUN_CORE.md`, `docs/design/MISSIONS.md`,
`docs/design/STORY_PLOT_DIAGRAM.md`, `data/game/pois.json`,
`data/game/base_sites.json`, `web/game.js`, `web/base.js`,
`web/base_build.js`, `web/weapons.js`, `web/touch_hud.js`, `web/story_state.js`,
`web/mid_late_arcs.js`, `web/reputation_wanted.js`, `web/guided_start.js`,
`web/start_route.js`, `web/survival_hud.js`, `web/survival_save.js`.

Labels: **[measured]** = seen in the repo at `7b803009`; **[inferred]** = read
from the code or doc but not run; **[guess]** = my judgment. The game was not
run. No phone test was run. No Reddit or forum sources are used.

---

## 0. Boss call (locked for this plan)

1. **The Bible is canon.** Where an old doc or the current code disagrees with
   the Bible, the Bible wins.
2. **The story is the spine.** Eli Thadberry, Rogersville town, the Hallows,
   the Shepherds, the Tollmen, Sam, and the missing years.
3. **The survival loop is the systems layer.** Skate, loot, defend, build and
   night stay as they are. Missions and beats use these systems; they do not
   replace them.
4. **Old docs are superseded where they disagree.** `docs/design/STORY_PLOT_DIAGRAM.md`
   (courier / radio kid / night 10), `docs/design/MISSIONS.md` and
   `docs/design/FUN_CORE.md` lose to the Bible. The full conflict list is in
   section 1. Where they do not conflict (for example, the free-roam sandbox
   rule and the phone HUD rules), this plan keeps them.
5. **No code in this job.** The five slices in section 4 are the build order
   for the next jobs. This doc changes only itself.

---

## 1. Conflict table — old docs against the Bible

Every row is a place where an old design doc disagrees with canon. "Call" is
what this plan builds.

| # | Topic | Old doc says | Bible says (canon) | Call |
|---|---|---|---|---|
| 1 | Protagonist | Unnamed courier, "Riders A–E are looks only" (`STORY_PLOT_DIAGRAM` §2) | Eli Thadberry, 24, from Waterloo; fixed identity and voice; hybrid dialogue | **Eli from minute one.** Cut the unnamed Courier. |
| 2 | Main story shape | Fixed 10-day run that ends at night 10 (`STORY_PLOT_DIAGRAM` §2, §8) | Ordered beats (early / mid / late); no fixed final night; endings open | **Beat chain, not a ten-day countdown.** The sandbox day clock stays. |
| 3 | Radio voice | Juno Hale, 15, on the Old Gym roof; the loop is a lure | Broken radio voice "help" on the outskirts; later Nathan at the town transmitter; Ruth's letter | **Broken "help" then Nathan.** Cut Juno and the lure loop. |
| 4 | Factions | Remnant, Spokes, Vault traders, Choir of the Shallows (`STORY_PLOT_DIAGRAM` §2) | Town council (May Doss, Curtis Hale, Leon Ward), Shepherds, Tollmen (separate and larger), Relay (Red Hollis) | **Bible factions only.** Cut Remnant, Spokes, Vault traders and Choir as factions. |
| 5 | Hallows | The Choir is the main hostile faction; Hollow waves every night from Day 2; every encounter is a fight (`STORY_PLOT_DIAGRAM` §2, §5) | Hallows act on survival instinct (reproduce, self-preserve, protect young); avoid treating every encounter as a fight; harvest is not hereditary | **Hallows are not always enemies.** Remove Choir. Keep non-story night raids as sandbox pressure. |
| 6 | Sam | No Sam in the old plot | Sam, 12, Eli's brother, taken at 4, raised by Shepherds; kinship and trust are separate beats; never a player companion; after the arc he stays an independent character | **Sam as canon.** Mid-game arc, not a companion. |
| 7 | Waterloo | No Waterloo in the old plot | Waterloo fell 8 years ago (Eli 16, Sam 4); do not enlarge the map; a playable return only if unused space exists inside the footprint; otherwise keep it off-map | **Waterloo off-map by default.** No map growth. |
| 8 | Ruth Bell | Not in the old plot | Dead before the main game; no rescue arc; Eli carries her letter to Nathan; how and when Eli and Nathan learn is open | **Dead, no rescue.** "Postage Due" letter choice stays. |
| 9 | Tollmen | No Tollmen; raiders and a toll at Redrock instead (`STORY_PLOT_DIAGRAM` Ch5) | Tollmen are a separate, larger faction; they arrive from beyond the map late; leader remembers Eli escaped; no local HQ before arrival | **Tollmen replace Redrock raiders as the late faction.** |
| 10 | Story endings | Two endings, Signal and Homestead, at the Beacon on night 10 (`STORY_PLOT_DIAGRAM` §8) | Resolve human mysteries through evidence and choices; keep the aliens incomprehensible; no final confirmation that a signal summons them; endings open | **Cut Signal / Homestead as canon.** Story ends on the Tollmen / Ruth / Sam outcomes; cosmic question stays open. |
| 11 | Required day and key gates | Story needs the car Day 5, pickup Day 7, SUV Day 8, Vault key, North Gate (`MISSIONS.md` §6, §9) | Required discovery must work with no contacts, no money, no unique item | **No gate on a required beat.** Day and vehicle gates may exist only for optional jobs. |
| 12 | Required givers | Story comes from givers at Town Hall, the bar, the Chapel, the school (`MISSIONS.md` §2, §6) | No required plot lead depends on the bar or council | **Della, the council and the bar are optional.** Their fallbacks are notes, radios and roadside evidence. |
| 13 | Currency | "Chits" pay mission rewards; traders hold key goods (`MISSIONS.md` §7) | A new currency circulates; its name and backing are open | **Keep the code name `chits` as a placeholder.** Do not make any story beat cost money. Owner names it later. |
| 14 | Story delivery | One mission engine with accepted / tracked slots, one pin, fail cards (`MISSIONS.md` §3, §5, §8) | Beats as short states; radio, note, dawn report, world mark, person; no cutscene; story never takes the controls (`STORY_PLOT_DIAGRAM` §9, kept) | **Beat chain on arrival / dawn / flag.** Do not add a quest log with accept slots for the main story. Optional side jobs may use cards later. |
| 15 | Story uses the survival clock | Every mission runs inside one daylight window and fails at Dusk (`MISSIONS.md` §5, §8) | Bible sets no Dusk deadline for the main story beats (for example "again two days later", "week prepare") | **Beats can span days.** The sandbox clock still runs; night still matters; a failed beat never erases progress. |
| 16 | Tone and look | Telltale comic ink, muted paper palette (`STORY_PLOT_DIAGRAM` header) | Bible sets no look | **No conflict; carry over.** Existing ink-and-watercolor look stays (`web/comic_look.js`). |
| 17 | Optional romance | Undecided (`STORY_PLOT_DIAGRAM` has none) | Optional late-game romance remains undecided | **Out of scope.** Owner decision later; not in these five slices. |
| 18 | Bar and child mission | `MISSIONS.md` jobs anchor on the strip and Town Hall; bar not canonical | The Last Stop bar, Della Price, chalkboard, optional "On the Way Home" child mission | **Bar is optional content.** Not required; not in these five slices. |

What is still valid from the old docs and stays in force: free-roam sandbox is
never blocked; one HUD goal line; short radio and note beats; phone-first
390×844 UI; no cutscene; 44 px targets; 4.5:1 text contrast; HUD failure text;
audio optional; the town is the main character.

---

## 2. Core loop in one page

**Rule:** every beat costs one of these four things: a skate line, a search,
a build or repair, or a choice. If a beat can pass with a menu click alone, it
does not belong. This keeps the FUN_CORE rule "story adds to drivers 1–10,
not replace them" without keeping FUN_CORE's superseded story text.

### First 5 minutes (Day 1, daylight window)

1. **Spawn at 1295 Turner Lindsey** (`web/game.js` `BOOT_SPAWN` [26, -630];
   `web/start_route.js` `START_1295`). The board is a few steps ahead, with
   Annie's crescent-moon-and-tree crest underneath **[measured in code]**.
2. **Intro card:** "DAY 1 · THE QUIET". Eli Thadberry, 24, Relay courier out of
   Waterloo. Ruth Bell's letter for her son Nathan is in his bag **[measured:
   `INTRO_LINES` in `web/story_state.js`]**.
3. **One tap to read the letter** (Radio button in the phone HUD, or the pause
   button). No timer. The player can close it and ride **[new: arrival card]**.
4. **Guided start [measured: `web/guided_start.js`]:** grab the board → search
   the first cache by the drive → follow Turner Lindsey about 140 m to 1205 →
   claim the lot → barricade the front door → find the three sedan parts → turn
   the key → stay alive until morning.
5. **Halfway through the first day (progress 0.5) the bag radio catches a
   broken voice: "…help…"** Then static. Outskirts, not town **[measured:
   `advanceEarlyStory` in `web/story_state.js`, `radioStaticBurst` in
   `web/game.js`]**.
6. **First night:** dusk warning, the raid clock, and the dawn report. The day
   clock is 600 s on Day 1, then 660 / 720 / 780 / 840 s (`web/day_cycle.js`); night starts at 0.8 of the day **[measured in
   `FUN_CORE` at `5a0e784`, not re-run]**.

**Player feeling at 5 minutes:** I am Eli. I have a letter I have not delivered,
a board, a house to claim, and a voice in the static.

### First hour (Days 1–3 in game time, one play session)

1. **Settle 1205:** claim, barricade, build a stash and campfire. The sedan runs
   (it opens the bag radio to Nathan, `maybeOfferNathanContact` **[measured]**).
2. **The "help" comes again two days later.** In the morning Eli can reach the
   signal. Ride to the outskirts (HELP_SITE, x 420, y -980).
3. **Set a trap on the radio bait, wait, catch a live hunter, walk him to
   town.** The town questions him; he stays silent; Eli makes him talk (three
   melee hits or the dialogue choice). He breaks: "More are coming. One week."
4. **Carry the letter to Nathan at the transmitter, meet Della at the Last
   Stop, take or skip the chalkboard job.** The settlement is attacked by
   Hallows; Eli fights beside the town. The council thanks him. The generator is
   sabotaged; Eli helps restore town power. He goes home to 1205, outside town,
   on his own grid.
5. **Loot runs and a night raid in between.** The survival loop is the filler
   and the texture: search a quiet yard, risk a loud store, get home before
   dark, mend the door.

**Player feeling at 1 hour:** the town owes me, and I owe the town one week.

### First weekend (Days 4–10+ in game time, several sessions and a few deaths)

1. **Mid game starts when Sam appears:** a small figure on the ridge who stands
   like Eli. Tracks run to 1205. Sam hides in the house — the player chooses:
   hide him, send him away, or hand him in. Hidden Sam wants fences and torches:
   "a few days of crazy defenses". The Shepherds come looking ("best since
   baby"). The brothers work the yard; trust stays its own beat. Sam sees the
   bull-horn brand and keeps the first prison secret.
2. **Late game starts on Highway 72:** the same toll seal is painted at every
   approach. Checkpoints on the strip. The council notice asks Eli about the
   seals. Vernon Pike claims at a roadside stop that he let Eli go — contradict,
   play along or leave; the signs already told the story. Bounty posters carry
   the bull-horn mark. The Tollmen ledger records Ruth's death and the family
   charges.
3. **The player's ending:** confront the collector, tell the families, take a
   cut, or leave. Tell Nathan about Ruth, or not. Sam's trust and path stand.
   The aliens stay unexplained.

**Player feeling after the weekend:** I know this town block by block, and the
story answered the human questions without answering the sky.

---

## 3. Every Bible beat mapped to a place and a system

Source of beats: Story-Bible-11 ordered list (early: 1–8, mid: Sam, late:
Tollmen) and Story-Bible-10 (missing years, Waterloo cast, arrival pitch,
Return Postage, the unknown). Sites are the scene coordinates already used by
`web/story_state.js` and `web/mid_late_arcs.js`; building names are the real
Rogersville places in `data/game/pois.json`.

System key: **skate** travel/route, **loot** search and haul, **build** place
and repair, **combat** melee/guns/traps, **dialogue** NPC card, **faction**
trust / wanted / Shepherds / Tollmen, **save** profile persistence.

### Early — the opening and the warning (Bible 11 beats 1–8)

| ID | Bible beat | Mission / world mechanic | Place in Rogersville | Systems needed |
|---|---|---|---|---|
| E1 | Lonely start; Eli; 1295 letter; crest crescent moon + tree; brand bull horns down the back (secret) | **Arrival.** Spawn at 1295, intro, one-tap letter, no NPC yet. Brand stays hidden until Sam sees it (M1). | 1295 Turner Lindsey (`START_1295` 26, -630); first cache at the drive; board just ahead | skate, dialogue (letter card), save |
| E2 | Little broken radio voice, barely there: "help". Outskirts, not town | **First radio call.** At 0.5 of the first day, static plus one word. Radio card replayable. | Bag radio anywhere; the voice is at HELP_SITE (420, -980), the wooded outskirts west of town | loot (day progress), dialogue, save |
| E3 | Hears it once; again two days later; investigates the next day; cannot reach for a few days | **Help 1 → Help 2 → Investigate.** Day-timed beat with one marker. Riding to the outskirts early still opens it (fail-forward). | HELP_SITE; the route out Turner Lindsey and the west back roads | skate, save |
| E4 | "Help" is a trap: hunters fish for towns with power and comms. Eli investigates, sets his own trap, catches a hunter, brings him to town | **Trap.** Set a snare on the bait radio, hide, wait, take the hunter alive, escort him (he follows). Melee only; a gunshot brings the wrong company. | HELP_SITE clearing; escort down Turner Lindsey into town | skate, combat, build (trap prop), save |
| E5 | Town questions him; he stays silent; beat him up to make him talk; more hunters come in one week | **Interrogation card + melee.** Three solid hits or the dialogue choice. Result: one-week deadline counter and a new objective. | Town Hall (The Ledger, `ledger` POI 2312, -2568) and the street outside | dialogue, combat, faction (town trust), save |
| E6 | First close Hallow watching. Nathan on the radio. Eli is nervous, holds Ruth's death back | **Hallow watcher.** One Hallow stands close and still; it watches and does not chase. **Nathan radio call** after the sedan runs; all three replies keep the lead; no first reply reveals Ruth's death. | Any yard near 1205; Nathan at the transmitter beside Town Hall (NATHAN_SITE 2351.7, -2547.1) | skate, dialogue, loot, save |
| E7 | Town stranger from Waterloo. Little Hallow attack; defend together; council thanks Eli first; Shepherd power sabotage | **Hallow street fight + generator.** Della or the chalkboard names Eli "Waterloo stranger"; Hallows enter the street; townspeople swing beside Eli; the council gives thanks first; the town generator is cut; repair it at the generator. | Last Stop bar (DELLA_SITE 2293.7, -2567.1); Town Hall; town generator (GENERATOR_SITE 2329.7, -2583.1); US-72 strip if the fight spills | combat, dialogue, faction, build/repair (generator), save |
| E8 | House 1205: only plot outside town, own grid | **Home base.** Claim 1205, build the yard, own stash and generator. The town does not own this lot. One-week counter keeps running. | 1205 Turner Lindsey (`HOME_SITE` 154, -683; base site `turner-1205-white-house`); barn, garage and shed for the car parts | build, loot, skate, save |

### Mid — Sam and the Shepherds (Bible 11 mid; Bible 10 "The brothers")

| ID | Bible beat | Mission / world mechanic | Place in Rogersville | Systems needed |
|---|---|---|---|---|
| M1 | Sam at a distance, looks like Eli; sneaks away, finds Eli; hides in the house | **Glimpse → tracks → hide.** Small figure on the ridge, then tracks to 1205, then Sam at the door. Player choice: hide him, send him away, or hand him in. | Ridge at the outskirts (GLIMPSE_SITE 420, -980); 1205 Turner Lindsey | skate, dialogue, faction (Sam trust), save |
| M2 | Crazy defenses: fences, torches, a few days | **Prepare.** Hidden Sam asks for fences and torches. Build from the base pieces at 1205, or skip. | 1205 yard (fence and gate pieces, campfire as torch point) | build, loot (wood, cloth), save |
| M3 | Shepherds find the house and come looking — "best since baby" | **Shepherd search.** A search event at 1205 after a few days: they want the boy. Settle it by hiding, handing over, or sending him away. | 1205 gate line; Turner Lindsey Road approach | combat or dialogue, faction (Shepherds), wanted, save |
| M4 | Brothers cool, working together; Sam stays his own person | **Work the yard.** Eli and Sam work the fence line. Trust rises slowly. Sam is never a follower and never player-controlled. | 1205 yard | build or skate, dialogue, save |
| M5 | Sam's first prison secret: he sees the brand and keeps it | **The brand.** Sam sees the bull horns. He does not tell the Shepherds. Records the secret; opens trust choices later. | 1205 house or barn | dialogue, save |
| M6 | (Bible 10) Kinship and trust are separate beats | **Kinship.** The birth name Samuel Thadberry and Eli's own face settle who Sam is, with or without a speech. Trust still needs its own work. | 1205 (coat tag, window, note) | dialogue or loot (note), save |

### Late — the Tollmen and Ruth (Bible 11 late; Bible 10 missing years, arrival pitch, Return Postage)

| ID | Bible beat | Mission / world mechanic | Place in Rogersville | Systems needed |
|---|---|---|---|---|
| L1 | Tollmen arrive from beyond the map, late; a separate and larger faction; no local HQ before arrival | **Toll seals.** The same toll seal is painted at every Highway 72 approach. No conversation is needed. Seeing one seal opens the arc. | Highway 72 west and east approaches; US-72 strip | skate, loot (evidence), save |
| L2 | Tollmen checkpoints; toll entrances; council asks Eli | **Checkpoint choice.** Pay, run the roadblock, ally, or go criminal. The council notice asks Eli about the seals; the notice stays if the council is gone. | Redrock Fuel / US-72 checkpoint (TOLL_CHECKPOINT 2255, -2680); Town Hall board (BOUNTY_SITE 2312, -2568) | skate, combat, dialogue, faction, wanted, save |
| L3 | Vernon Pike recognizes Eli at a roadside stop; claims he released him. Contradict, play along or leave. If missed, new toll signs reveal the occupation | **Pike encounter.** Optional conversation; the signs told the story already. Pike remembers Eli escaped and stayed free. | US-72 strip roadside stop (PIKE_SITE 2180, -2650) | dialogue, faction, wanted, save |
| L4 | Bounty; hide; prison record | **Waterloo bounty.** Bounty posters carry the bull-horn mark. Wanted heat makes the road harder; the brand is on Eli's back, not an item to lose. | Town Hall board; checkpoints | wanted, faction, skate, save |
| L5 | Ruth's death; the letter's reply; families charged for deliveries to the dead | **Return Postage / ledger.** The Tollmen ledger records Ruth's date of death (before Eli arrived) and charges to families. Eli can decide whether to tell Nathan, and whether to confront the collector, tell the families, take a cut or leave. The ledger still means something if Nathan is gone or Eli never took the letter. | Cypress Vault ledger (LEDGER_SITE 2352, -2518); Nathan's transmitter; the Last Stop | loot (ledger), dialogue, faction, save |
| L6 | Tollmen occupation resolved; main story finishable | **Resolve.** Confront Pike, use the ledger, or leave. Records the player's line. Main story completes; free roam and the sandbox continue. | Roadside / strip / any lead site | dialogue, faction, wanted, save |

### Bible facts that stay rules for every beat

- **The unknown:** no explanatory encounter, translated manifesto, or final
  proof that a radio signal summons the aliens. No beat answers the cosmic
  question.
- **Waterloo:** not on the map and not enlarged. A playable return is allowed
  only if unused space exists inside the existing footprint. Until then the
  return stays in text and notes, and the main story works without it.
- **Teddy:** optional local legend, kept separate from the aliens. Not in these
  five slices.
- **Sam after the arc:** independent character. He can spread the true story
  that Pike released Eli only if he trusts Eli; that is an optional writer
  branch, not a required beat.
- **Ruth:** dead before the main game. No rescue arc. When Eli tells Nathan is
  the player's choice, never automatic.

---

## 4. What exists today, what is new, what gets cut

Checked by reading files at `7b803009`; not run in a browser.

### Exists today [measured in files]

| Area | What exists | Files |
|---|---|---|
| Eli and the letter | `ELI` (Eli Thadberry, 24, Waterloo, crescent-tree crest, bull-horn brand), `RUTH_LETTER`, `INTRO_LINES`, `CREST_SVG`, `TITLE_INTRO` | `web/story_state.js` |
| Arrival and first day | Spawn at 1295, intro card, guided start (board, loot, 1205, claim, barricade, three sedan parts, morning, chapel, strip), 1295→1205 route and blueprint sites | `web/game.js` (`BOOT_SPAWN`, `INTRO_LINES`), `web/guided_start.js`, `web/start_route.js`, `web/entrance.js` |
| Postage Due | Nathan contact fires when the sedan unlocks; three replies (`warm`, `guarded`, `silent`); `ELI_HOLDS_BACK`; letter readable in the pause panel | `web/story_state.js`, `web/game.js` (`renderStoryPanel`, `story-btn`) |
| Early arc E2–E8 | Full early state chain `help1 → help2 → investigate → trap → hunter-coming → caught → town → silent → week → nathan → della → defend → council → power-out → power → home → early-done`; in-world hunter, Nathan, Della, council, generator, town lights, Hallow street fight, escorts, melee beat | `web/story_state.js` (`advanceEarlyStory`, `NPC_DIALOGUES`, `applyHunterMeleeHit`), `web/game.js` (`earlyUseAction`, `tickEarlyStory`) |
| Mid and late logic | Sam stages (`glimpse → sneak → hide → defend → search → kinship → brothers → secret → mid-done`) and Tollmen stages (`seals → checkpoints → council → pike → bounty → resolve → late-done`); choices; fail-forward leads; worst-case walker `walkFailForwardMainStory` | `web/mid_late_arcs.js`, wired in `web/game.js` (`createMidLateArcs`, `tickMidLateStory`, `midLateUseAction`) |
| Crime, wanted, factions | Wanted 0–5, crime kinds, faction ids (`rogersville`, `relay`, `shepherds`, `tollmen`), important NPCs, `FALLBACK_ROUTES`, quest contacts | `web/reputation_wanted.js`, `web/game.js` |
| Character animation | Story figure rig, clips by role and stage (Nathan `RepairTech`/`UseRadio`, Della `BartendWipe`, hunter `TiedCapturedIdle`, Hallow `HallowStalk`, raider, Sam, Pike) | `web/story_actors.js`, `web/game.js` (story cast), `web/anim_manifest.js` |
| Survival loop | Day clock, dusk/night, weather, one-tap loot with noise, night raid and siege, dawn report, storage crates, save profile, chits, revives | `web/loot_director.js`, `web/night_raid.js`, `web/siege.js`, `web/weather_systems.js`, `web/day_cycle.js`, `web/survival_save.js`, `web/survival_hud.js`, `web/storage_wiring.js` |
| Base building | Claim a lot, 2 m grid, floor/wall/door/roof, campfire, bedroll, stash, fence, gate, workbench, rack, water collector, garden plot, beacon, barricade; 1205 is the Day-1 home | `web/base.js`, `web/base_build.js`, `web/base_house.js`, `data/game/base_pieces.json` |
| Weapons and combat | 7 weapons and 5 tools (board, bat, knife, crowbar, hatchet, hammer, pistol, shotgun, rifle); melee swing, gun noise, hit feel | `web/weapons.js`, `web/game.js` |
| Phone HUD | Analog stick, Go/Ollie, survival slice buttons: Radio 46 px, Use 48 px, Swing 48 px, Sneak 46 px, Dodge 46 px, Cycle 44 px; safe-area insets; Radio opens the story panel | `web/touch_hud.js`, `web/survival_hud.js` |

### New — gaps this plan asks for [inferred from code and Bible]

| Gap | Why it is needed | First slice |
|---|---|---|
| Arrival card for Ruth's letter at 1295, one tap, replayable, plus a clear first "help" radio card (visible word plus optional static) | The letter and the broken "help" are the Bible's opening. Today the letter lives in the pause panel and "help" is a HUD line plus static burst at 0.5 progress | 1 |
| Hunter-dead and hunter-fled fallback for E4–E5 | Today the hunter must be caught alive. The Bible requires the one-week warning even when the player kills or loses him | 2 |
| Grandfather clock: one-week deadline must be visible and must not expire into a fail state | "One week to prepare" needs a readable counter and a soft arrival of the Shepherds, never a fail | 2 |
| Named council: May Doss (pantry), Curtis Hale (patrols), Leon Ward (pumps) | Bible cast; today the council is one generic stage | 3 |
| Hallow watcher behaviour (E6): stands, watches, does not chase until provoked | Bible beat 6; today Hallows in story are only a fight | 3 |
| Make Della, Nathan's letter and the council optional for the main line | Bible: no required plot lead depends on the bar or council. Today early states route through Della and the council | 3 |
| Sam visible at 1205 for all mid stages; Shepherd search as a world event at the gate, not only a state text | Mid arc exists as logic; the player needs to see Sam and the search | 4 |
| Ruth's death reveal and the ledger meaning (tell Nathan or not; families charged; Nathan dead or absent still works) | Bible Return Postage; today the late logic tracks `ledgerFound` but the reveal is not a played beat | 5 |
| Pike sign-only path when the conversation is missed, and signs that name the occupation | Bible arrival pitch; today `pike-leave` and seals exist but the sign reveal needs a check | 5 |
| Whole-story fail-forward walker (early + mid + late) with combined failures | `walkFailForwardMainStory` covers mid/late only | 2, then every slice |
| Phone QA pass for every slice at 390×844 | Existing QA notes call phone checks unverified | 1–5 |

### Gets cut [inferred]

| Cut | Where it lives now | Replacement |
|---|---|---|
| Unnamed Courier, bag package, Riders A–E | `STORY_PLOT_DIAGRAM.md`, old copy in `web/game.js` if any remains in title/intro | Eli, Ruth's letter |
| Juno Hale and the Old Gym radio loop lure | `STORY_PLOT_DIAGRAM.md` | Broken "help" then Nathan |
| Remnant, Spokes, Vault traders, Choir of the Shallows | `STORY_PLOT_DIAGRAM.md` | Town council, Relay, Shepherds, Tollmen |
| Beacon, Signal and Homestead endings, night-10 finale | `STORY_PLOT_DIAGRAM.md`, `docs/OBJECTIVES_DAYGATING_SPEC.md` story gates, old `MISSIONS.md` Story 5 | Tollmen resolve, Ruth ledger, Sam outcome; free roam continues |
| Old chapter names and the ten-day story countdown | `STORY_PLOT_DIAGRAM.md`, `MISSIONS.md` §6 | Early / mid / late beat chain from this plan |
| Story gates on car, pickup, SUV, Vault key, North Gate | `MISSIONS.md` §6 | Optional only; required beats have a no-gear route |
| "Hollow" as the story name for Hallows | old docs; internal variable names such as `hollowFight` in `web/game.js` | User-facing text says **Hallows**. Internal ids may stay for now to avoid churn |
| Redrock raiders as a story faction | `STORY_PLOT_DIAGRAM.md` Ch5 | Tollmen checkpoints at Redrock / US-72 |
| Old `FUN_CORE` story examples (dusk survivor choice, raider toll, night-10 Beacon) | `FUN_CORE.md` drivers 7–8 | Bible beats; keep the drivers, drop the examples |
| Ruth rescue arc | never canon | No rescue. Letter and ledger only |

Not cut: the `FUN_CORE` ten drivers, the phone HUD, the loot noise
rule, the base build set, guns and melee, the survival save, weather, the
dawn report, free skate and the 2:00 run.

---

## 5. Build order — five slices, smallest first, phone first

Each slice ends in something a player can play on a phone from a fresh
profile. Slice 1 comes first because it is the opening the Bible names. No
slice needs a new model, a Blender edit or a PC build. Where a slice needs a
missing actor, it uses the existing story rig and clip set in
`web/story_actors.js`; new character art is a separate lane.

### Slice 1 — Arrival (smallest, the opening)

- **Bible beats:** E1, E2. Opening at 1295 with Ruth's letter, then the broken
  radio "help".
- **Playable result:** Fresh Survival start → intro card names Eli and the
  letter → one tap reads Ruth's letter → guided start on the board → at half
  daylight the bag radio crackles "…help…" with the radio card and objective
  line → first night and dawn report. Done in one sitting.
- **Already in code:** spawn, intro lines, letter text, help line and static,
  guided start, radio button.
- **New work:** arrival letter card (replace "pause to read" as the first
  touch), radio call card with replay, make the "help" call fire in the first
  five minutes on a phone, save `letterRead` and the help stage.
- **Main files:** `web/story_state.js`, `web/game.js`, `web/touch_hud.js`,
  `web/survival_hud.js`, `web/guided_start.js`.
- **Phone focus:** the first screen at 390×844; letter text legible without
  zoom; radio card clears the stick and orbs.

### Slice 2 — Outskirts and the trap

- **Bible beats:** E3, E4, E5.
- **Playable result:** From the first "help" the player can wait two days for
  the second call or ride to the outskirts; set a trap, catch or lose the
  hunter, walk him to town, interrogate and make him talk; the one-week
  counter appears. Playable even if the hunter dies.
- **Already in code:** the full chain, trap use action, escort, melee beat,
  dialogue cards.
- **New work:** hunter-dead fallback, one-week counter on the HUD, the early
  fail-forward test walker, save at each beat change.
- **Main files:** `web/story_state.js`, `web/game.js`, `web/survival_hud.js`,
  `web/reputation_wanted.js` (witness/hostile contacts), tests.
- **Phone focus:** Use prompt reachable at the trap; escort readable; dialogue
  choice buttons 44 px or more.

### Slice 3 — Town, Hallows, power and 1205

- **Bible beats:** E6, E7, E8.
- **Playable result:** A Hallow watches from a distance and does not chase;
  Nathan answers on the radio and Eli holds back Ruth's death; the town street
  fight with the council, the generator repair, and 1205 as home on its own
  grid. The player can skip Della, the letter hand-over line and the council
  and still reach the mid game.
- **Already in code:** Nathan/Della/council dialogues, Hallow street fight,
  generator, home beat, 1205 base pieces.
- **New work:** named council roles (May Doss, Curtis Hale, Leon Ward), Hallow
  watcher, optional Della/council fallback, town power as a visible world
  change, shepherd sabotage note.
- **Main files:** `web/story_state.js`, `web/game.js`, `web/base.js`,
  `web/base_build.js`, `web/story_actors.js`, `web/reputation_wanted.js`.
- **Phone focus:** fight readable in the street; generator marker reachable;
  home beat fires on the 1205 lot.

### Slice 4 — Sam and the Shepherds

- **Bible beats:** M1–M6.
- **Playable result:** After the mid arc opens, a small figure shadows Eli on
  the ridge; tracks lead to 1205; Sam asks to hide. Build fences or torches
  from the base set, hold 1205 until the Shepherds come looking, settle Sam
  (hide, hand over, send away), work the yard, keep the brand secret, learn
  kinship. Sam stays visible and independent.
- **Already in code:** the full mid state machine, choices, fail-forward
  packs, Sam figure and ticks at 1205, save state.
- **New work:** Sam visible for every mid stage, Shepherd search as a world
  event at the 1205 gate with the existing rigs, connect fence/torch choices to
  real placed pieces, combined-failure route check.
- **Main files:** `web/mid_late_arcs.js`, `web/game.js`, `web/story_actors.js`,
  `web/base_build.js`, `web/reputation_wanted.js`.
- **Phone focus:** 1205 gate event readable; no marker inside the house
  footprint; building with Story cards open is not possible.

### Slice 5 — Tollmen and Return Postage

- **Bible beats:** L1–L6.
- **Playable result:** Toll seals on Highway 72; checkpoint at Redrock (pay,
  run, ally, criminal); council notice; Pike at the roadside stop (or the
  signs alone); bounty posters with the brand; the Cypress Vault ledger showing
  Ruth's death and family charges; Eli chooses whether to tell Nathan and how to
  resolve the Tollmen. Story completes; free roam continues.
- **Already in code:** late state machine, checkpoint choices, Pike stance,
  seal evidence, wanted path, `walkFailForwardMainStory` for mid/late.
- **New work:** Ruth death reveal and tell-Nathan choice, ledger beat when
  Nathan is gone or the letter was never taken, sign-only Pike fallback,
  completion state that does not end the sandbox, whole-story failure walker.
- **Main files:** `web/mid_late_arcs.js`, `web/story_state.js`, `web/game.js`,
  `web/reputation_wanted.js`.
- **Phone focus:** checkpoint roadblock readable and passable on skate; ledger
  text fits 390×844; long late objectives do not clip.

**Why this order is smallest first:** Slice 1 adds no new state machine. Slice
2 closes the first fail-forward hole. Slice 3 adds named people and one
non-fight Hallow. Slice 4 reuses the base loop. Slice 5 is the most writing and
the most branching; it goes last.

---

## 6. Player-freedom rule and fallback routes

**Bible rule:** a choice can end a friendship, a job or a particular ending.
It must never prevent the player from finishing the main story. For each
required discovery, a route must work with all contacts dead or hostile, no
money and no unique item. Test combined failures, not single ones. Let the
consequences stand.

How each route meets the rule:
- A fallback never uses money, a key, a unique item, or a living friendly NPC.
- A fallback is in the world before it is needed (painted seal, note, poster,
  radio loop, tracks). It is not given by a dead person.
- A dead or hostile contact may change dialogue and trust. It must not remove a
  required lead.
- The Bible says what the player must discover, not who must tell them.

| Required discovery | Primary route (contact alive) | Fallback when contact is dead, hostile, or missing | Money or unique item needed? | State in code today |
|---|---|---|---|---|
| E1 Letter and arrival | Letter in Eli's bag at 1295 | Letter is in the bag from spawn; the intro card names Eli and the goal even if the card is dismissed | No | Exists (`RUTH_LETTER`); arrival card is new |
| E2–E3 Broken "help" twice | Radio call at 0.5, then day + 2, then the next morning | Ride to the outskirts HELP_SITE after the first call; or wait to day + 3 | No | Exists (`advanceEarlyStory`) |
| E4 Trap and hunter | Trap on the bait, catch the hunter alive | If the hunter dies or escapes: a torn Shepherd slate and tracks at the trap say the same thing; next morning the note appears at 1205 | No | New (today catch is required) |
| E5 More hunters in one week | Interrogate the hunter in town; beat him until he talks | If the hunter is dead or silent for good: a Shepherd warning note on the Town Hall board and a radio intercept give the same one-week line | No | Partial; E5 needs the fallback |
| E6 Nathan, letter, transmitter | Nathan at the transmitter; all three replies keep the lead | Ruth's letter text and the transmitter tone point to the tower; the panel is labeled and repair notes sit in the cabinet. If the letter is lost, the tower still stands | No unique item required by the fallback | Exists (silent choice); letter loss needs a check |
| E6 Ruth's death held back | Eli knows, Nathan does not | Never revealed by a fallback beat; the player decides later (L5) | No | New in Slice 5 |
| E7 Della, job, Hallow fight | Della at the Last Stop; chalkboard job; street fight | Job is on the chalkboard; fight happens whether or not Eli took the job; townspeople fight beside him; if Eli is down or away, the event resets | No | Exists; must be made optional |
| E7 Power sabotage | Council asks; generator repair | Cut wires are visible at the generator; repair needs no parts or money | No | Exists (`repair-power`) |
| E8 1205 home | Council gives 1205 | The 1205 lot can be claimed without council permission or money | No | Exists (`base_build` claim); confirm no council flag gate |
| M1 Sam glimpse and hide | Sam at the ridge, tracks, Sam at 1205 | Torn Shepherd slate, roadside footprints, note under the 1205 door, thin radio voice | No | Exists (`FAIL_FORWARD`, `failForwardLead`) |
| M1–M3 Sam dead or handed in | Hide, defend, settle the search | If Sam is dead: Shepherd boot prints and the coat tag still give kinship; the search still resolves. If turned in: the search closes but the late arc still opens | No | Partial (`samAlive` exists); dead-Sam path needs a check |
| M2 Defenses | Sam asks for fences and torches | Fence posts and torches are already in the 1205 ditch; skipping is allowed | No | Exists (choice `skip-defense`) |
| M4–M6 Kinship, brothers, brand secret | Sam talks, works the yard, sees the brand | Coat tag stitched `SAMUEL THADBERRY`, tool marks on one post, a bull-horn drawing in Sam's coat | No | Exists (notes, radio, roadside) |
| L1 Toll seals | Council notice or checkpoint talk | The same seal is painted at every Highway 72 approach; seeing one seal is enough | No | Exists (`sealsSeen`) |
| L2 Checkpoint | Pay 4 chits, run, ally or criminal | Run the roadblock or walk around it on the board; the council notice stays on the board if the council is gone | No (pay is optional) | Exists (`pay-toll` is optional, `run-roadblock` exists) |
| L3 Pike | Pike at the roadside stop | New toll signs on the roads name the occupation and the claim without a conversation; Pike can be left | No | Exists (`pike-leave`); sign-only text needs a check |
| L4 Bounty and brand | Bounty posters at Town Hall | The poster is on the public board; the brand is on Eli's back and cannot be lost | No | Exists (`read-bounty`) |
| L5 Ruth's death and ledger | Nathan gives a reply; ledger at Cypress Vault | The ledger is readable in the vault whether Nathan is gone or Eli never took the letter; the families' names are in it | No | Partial; reveal beat is new |
| L6 Resolve Tollmen | Pike, the ledger, or the road | Confront, tell families, take a cut or leave; any of these completes the main story | No | Exists (`resolve` choices) |

### Combined failures to test (not single failures)

Each case sets several failures at once and then plays the required chain
from the opening to story complete, on a phone, from a fresh or debug-set
save. "Debug only sets the state; the route itself is played normally."

| Case | Starting state | Must still work |
|---|---|---|
| F1 All gone | Every town contact dead (Nathan, Della, May, Curtis, Leon, Red, Sam, Pike, hunter), wanted 5, 0 chits, empty pack, no keys, no letter | E1–L6: every required discovery and main story complete |
| F2 All hostile | Same list hostile (not dead), wanted 5, 0 chits, empty pack | Same, with no required friendly conversation |
| F3 Money and gear zero | All contacts alive, wanted 5, 0 chits, no unique items, no vehicle beyond the starting board | Story never asks for money or a key; checkpoint can be run |
| F4 Sam dead, contacts dead | Sam dead, all other contacts dead, 0 chits, no pack | Mid arc completes; kinship still known; late arc opens |
| F5 Nathan dead, no letter | Nathan dead, letter lost, 0 chits, empty pack | E6 transmitter lead, L5 ledger still readable and meaningful, resolve completes |
| F6 Hunter dead | Kill the hunter at the trap, then play | One-week warning still appears; E5 completes |
| F7 Council dead or hostile, member dead | All three council members dead or hostile, 0 chits | 1205 claim, generator repair, council notice, endgame still reachable |
| F8 Criminal path | Robbery, kill, wanted 5, join Tollmen or take a cut | Consequences stand (guards, prices, dialogue) but main story completes |

Today `walkFailForwardMainStory` in `web/mid_late_arcs.js` covers mid and late
with dead contacts, wanted 5, 0 chits and no items. The early arc and the
combined cases above need a matching walker and phone runs.

---

## 7. Done bar

A slice is done when all of these are true:

1. **Playable from a fresh profile on a phone:** the slice's full beat chain
   runs start to finish on a real phone or a 390×844 portrait viewport with
   touch input. No console and no keyboard are needed.
2. **No dead end:** each required discovery in the slice advances under the
   combined-failure cases that touch it (section 6). The story never cuts the
   player off from the sandbox, and the sandbox never cuts the player off from
   the story.
3. **Story beats are short and do not steal control:** no cutscene, no forced
   camera, no more than one goal line (70 characters or fewer) on the HUD.
4. **The survival loop still carries it:** every beat uses skate, loot, build,
   combat, dialogue or a world mark; no beat is a menu click only.
5. **Consequences stand:** a choice can change trust, wanted, a gate, a
   person's presence or an ending line. It cannot remove a required lead.
6. **Save is safe:** reload at any beat restores the same beat. A failed save
   shows a HUD message. Old saves load cleanly; a missing story field falls
   back to a safe default, not an error.
7. **Bible text only:** no cut names or cut terms appear in player-facing text
   (see the cut check Q11).
8. **No console failures:** every error and refusal goes to the HUD; audio is
   optional; missing models fail soft.
9. **Scope held:** no Blender, no model edit, no new map area, no new
   dependency. Slice 1 starts only after its beat list and copy are signed off.

---

## 8. Exact QA checks on a phone (390×844 portrait)

Run on an iPhone-class phone or a 390×844 portrait viewport at 3× device
pixel ratio, touch on, safe areas on (notch and home bar). Clear the profile
before a fresh run. Record each check as PASS or FAIL with a screenshot.
These checks were **not run** for this doc.

| ID | Check | How | Pass condition |
|---|---|---|---|
| Q1 | Title to play | Open the game at 390×844. Tap Survive. | Title fits without horizontal scroll; Survive target is at least 44×44 px; Survival starts with no console error |
| Q2 | Arrival card | On the first start, read the intro card. | Card title and lines are inside the safe area; readable without zoom; tap dismiss works; game is paused only while the card is open |
| Q3 | Ruth's letter | Tap Radio once at spawn. Read the letter. Close. | Letter opens on one tap from a 44 px or larger target; all lines reachable by scroll; text contrast at least 4.5:1 on the card; close returns to play with position and clock unchanged |
| Q4 | First "help" | Play or wait to 0.5 of Day 1. | "…help…" appears once as a radio card and once as the objective line; the line is 70 characters or less and does not clip at 390 px; static sound is optional; the call can be replayed from Radio |
| Q5 | Guided start | Play board → loot → 1205 → claim → barricade → car parts. | Each step advances by itself or one Use tap; every prompt target is at least 44×44 px; no prompt is hidden under the stick, Go, Ollie or the action stack |
| Q6 | Control layout | On any Survival screen with the story HUD on, check every corner. | Stick (132 px base, bottom-left) and Go/Ollie (76 px, bottom-right) are clear of story cards; Radio 46 px, Use 48 px, Swing 48 px and the rest of the slice buttons are at least 44×44 px with 4 px or more gap; the pause button is clear of the score pill; top and bottom safe-area insets apply |
| Q7 | No overlap of cards | Trigger a radio call, a toast, an objective update and a dialogue in the same minute. | Only one card competes for the top-centre area; no card overlaps the weapon/ammo strip or the Use pad; a card auto-dismisses and can be dismissed by tap |
| Q8 | Markers are reachable | For each story site in the slice, ride to the marker. | The marker shows a ring within 60 m; the target is not inside a building footprint; the Use prompt appears inside the stated radius (6 m Nathan/Della, 8 m trap/generator, 14 m 1205, 18 m help site, 16 m mid/late leads); the arrow distance matches the walk |
| Q9 | Night and dawn | Stay out past dusk, take a hit, reach dawn. | Dusk warning is visible; night reads as night; HP is readable on the needs panel; dawn report shows; story state is unchanged by the night |
| Q10 | Save and reload | Mid-slice, reload the page and return. | Same beat, same objectives, letter read flag and help stage persist; the save line shows saved; with storage disabled the failure shows on the HUD and the game continues |
| Q11 | Cut check | Search all player-facing story text. | No occurrence of Courier, Juno, Beacon (as an ending), Signal/Homestead ending, Remnant, Spokes, Choir, Vault traders, night 10, or "Hollow" as the story name. "Hallows" is the only name |
| Q12 | Fallback lead | Run the combined cases for the slice (F1–F8 as they apply). | Every required discovery shows a lead and advances without money, unique items or a live friendly contact; consequences (wanted, trust, dead people) still show |
| Q13 | Dialogue choice | Open each dialogue card in the slice. | Card fits 390 px; each choice is at least 44 px tall; no consequential choice is made automatically; closing the card never advances the beat or spends anything |
| Q14 | Story plus build | Open the build panel, then trigger a story beat. | Story cards do not fire while the build panel is open; the build panel target sizes are unchanged; closing it returns to the same beat |
| Q15 | Audio off | Mute the phone and repeat Q4 and Q13. | No text is lost; no beat is blocked; no error |
| Q16 | Bible end state (Slice 5) | Finish the late arc by any resolve choice. | Main story marked complete; the game returns to free roam; no ending screen locks the save; the aliens are not explained |

**Readability numbers to hold (game-ui-ux):** text at least 16 px at 390 px
width; contrast at least 4.5:1 for body text and 3:1 for large text and key
icons; no colour-only meaning (every choice has a word label and an icon);
reduced-motion setting removes card animation.

**Pacing and reachability checks (level-design):** before each slice closes,
run a reachability walk from each one-way step (for example the trap clearing
or the 1205 gate event) back to a save or exit, and confirm no beat puts a
required marker behind a vehicle gate, a key or a hostile-only door. Keep the
beat curve sawtooth: action beat, then a calm base or travel beat. The existing
sequence already rests between the trap, the town fight and the mid arc.

---

## 9. Open items for jesce

1. **Beat order in play:** is the early chain fixed in the Bible-11 order, or
   may the player meet Nathan, the council or the Tollmen seals early and have
   the beat recognized out of order? The Bible allows recognizing the seal
   early; this plan assumes the early order is fixed and mid/late can be met
   early.
2. **Ruth's death reveal:** who tells Nathan, when, and whether Eli can learn
   it later. The Bible leaves this open.
3. **Sam:** can Sam die or be handed in for good? This plan keeps the main
   story finishable in both cases and keeps Sam off any player companion
   control.
4. **Council names and roles:** confirm May Doss (pantry), Curtis Hale
   (patrols) and Leon Ward (pumps), and whether Della and the council stay
   fully optional as the Bible requires.
5. **Pike and the Shepherds as actors:** the logic exists, the figure rig
   exists, but no new models are in this plan. Confirm that the five slices may
   use the existing rig and clip set, with new character art in a later lane.
6. **Waterloo return:** keep it off-map (my recommendation under the current
   footprint), or pay for a footprint check for unused space.
7. **Currency:** name and backing; until then `chits` stays the code word and
   no story beat costs money.
8. **Endings:** confirm that Signal/Homestead are dead and the story ends on
   Tollmen resolve, Ruth's ledger and Sam's outcome, with free roam open after.
9. **Old docs:** should `STORY_PLOT_DIAGRAM.md` and `MISSIONS.md` get a
   "superseded by BIBLE_GAMEPLAY_PLAN" header, or stay as history? This PR
   does not edit them.
10. **Slice 1 sign-off:** approve the arrival card and the first "help" copy
    before code starts.

---

## 10. Status

**ISSUES.** The plan is complete as a doc. No code was changed and no phone
check was run. Items that block code work are the ten owner answers in section
9, mainly the beat-order rule and the Ruth reveal; the phone QA in section 8
must be run by a person with a phone before any slice is called done.

