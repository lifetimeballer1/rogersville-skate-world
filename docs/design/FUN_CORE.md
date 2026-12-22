# Fun core — what makes the moment-to-moment play good

Status: design note, 2026-12-18. No game code changes.
Purpose: lock what makes *Rogersville: After the Quiet* fun before story and
missions are added.

Evidence rule for this doc: developer talks and postmortems, published
interviews, official store pages, named-outlet reviews with scores, official
sales or player counts, and measured repo data. No Reddit, forum or player
posts. Where a point is a judgment, it says so.

Repo grounding (read at origin/feat/rogersville-skate-world `5a0e784`):

- `docs/SURVIVAL_DESIGN.md` — loop, map scale, ten-day curve.
- `docs/SURVIVAL_PACING_AUDIT.md` — clock, route times, raid solvency.
- `docs/LOOT_AND_BASE_DESIGN.md` — one-tap loot, places, house pieces, tiers.
- `docs/OBJECTIVES_DAYGATING_SPEC.md` — objective chain and vehicle gates.
- `docs/LANDMARKS_BLUEPRINT_POIS.md` — landmarks and blueprint POIs.
- Code facts: day length 600 s Day 1, then 660 / 720 / 780 / 840 s (`web/day_cycle.js`
  `dayLengthFor`), night at 0.8 of the day (`SWARM_NIGHT_AT` at
  217), loot places with noise radius (`web/loot_director.js`), night raiders
  (`web/night_raid.js`), weather (`web/weather_systems.js`), weapons
  (`web/weapons.js`), base pieces (`web/base_house.js`, `web/base_build.js`).

Labels: **[today]** = exists in code; **[small]** = a small change, not built;
**[judgment]** = my call, not a measured fact.

---

## Why players stay in these games (evidence)

- **Reach and retention are large.** Rust reports "16,000,000+ Copies Sold" and
  a "244,000+ Peak Player count" [1]. GTA V has sold about 200 million units,
  and GTA V and GTA Online grew their audience 35% and 23% in a year [8].
  Telltale's The Walking Dead made over $300 million across 80 million
  episodes sold [7]. DayZ set a record of 501,222 concurrent players in 2024
  [14]. Project Zomboid had over 2 million players by 2022 [18]. State of
  Decay passed half a million paid downloads in its first week [19].
- **Loss gives value.** Dean Hall on permadeath: it "gave you a sense of
  value, because you could lose something" and the stories "were unique and
  not scripted" [12]. Rust: "There's really no safety net in this game…
  You'll lose everything on you" [4]. State of Decay review: permanent death
  means "losing characters with high skills across the board carries with it
  a real sense of loss" (8/10) [20].
- **No missions does not mean no pull.** DayZ official page: "There are no
  missions or quests. Your story will be written by facing the unpredictable
  challenges" [13]. Project Zomboid official page: "It asks one simple
  question – how will you die?" [16]. Eurogamer: "You'll invest hours to make
  agonising progress, fail almost constantly, and yet still dive straight back
  in" [17].
- **Choices, not branches.** Telltale postmortem: "There are deliberately no
  right or wrong choices"; you "have to deal with the fallout of those
  choices" [5]. IGN review: "you choose, and the game moves on – adapting its
  story to each decision" (9.3/10) [6].
- **Freedom plus authored missions.** IGN on GTA V: "tremendous freedom to
  explore an astonishingly well-realised world and tells a story that's
  gripping" (10/10) [9]. GTA III review: "a great deal of fun to be had by
  simply exploring the world around you" (9.6/10) [11]. GameSpot on GTA
  Online: variety in the open world is its asset, and "it's the structured
  activities that will keep me coming back" (7/10) [10].
- **Base and day/night as the frame.** Rust store page: "Design and build
  bases to store your loot, defend your territory" and "There are no rules in
  Rust but the ones you make for yourself" [2]. DayZ's update says smoother
  day-to-night transitions "help make you feel more immersed" [15]. Project
  Zomboid: "Day turns to night. The electricity falters. Hordes migrate" [16].

Common thread [judgment]: the fun is in the run, the risk to the haul, and the
small place you make yours. Story and missions must sit on that, not replace
it.

---

## Top 10 fun drivers (ranked)

Ranking is my judgment, based on the evidence below and the current build.

### 1. The haul you can lose

**What it is.** What you carry is at risk until you bank it. Death or lateness
takes something from you.

**Why it hooks.** Value comes from possible loss. Dean Hall ties permadeath
directly to value [12]. Rust's diary describes losing everything on you with
no safety net [4].

**Example.** DayZ: permadeath "gave you a sense of value, because you could
lose something" [12]. State of Decay: permanent death makes losing a skilled
survivor a real loss [20].

**In our game.** **[today]** Night starts at 0.8 of the day (`SWARM_NIGHT_AT`).
The design takes 50% of carried loot if the clock hits 0:00
(`docs/SURVIVAL_DESIGN.md` §3). Bails drop loot. Night raiders hit the base
(`web/night_raid.js`).
**Small change.** Show haul value and the at-risk amount on the HUD, next to
the clock. One number, always visible.

### 2. The run out and the ride home

**What it is.** A fixed safe window. You choose how far to go and when to turn
back.

**Why it hooks.** A hard deadline makes every stop a decision. DayZ and
Project Zomboid both build tension from scarcity and the day cycle [13][16].
GTA's open world still keeps players on structured goals [10].

**Example.** DayZ: "Loot and gear are scarce" in an open world with no
missions [13].

**In our game.** **[today]** `dayLengthFor`: 600 s Day 1, then 660 / 720 / 780 / 840 s from Day 2 on (`web/day_cycle.js`). Skate cruise is 5.82 m/s, so speed is map access
(`docs/SURVIVAL_PACING_AUDIT.md` §0). Vehicles unlock by day
(`docs/OBJECTIVES_DAYGATING_SPEC.md` §1.2). The audit puts a perfect Day-1 run
near the 192 s pre-swarm wall.
**Small change.** Make the Golden and Dusk warnings loud on a phone: full
banner, clock colour change, sound. The audit shows the Day-1 margin is thin,
so the warning is the fair warning.

### 3. Building your own place from an empty lot

**What it is.** You turn bare ground into a sealed house with your own hands.

**Why it hooks.** Ownership makes loss matter [12]. Rust's pitch is designing
and building bases to store loot and defend territory, with rules you make
[2]. State of Decay sells "base building… with permanent consequences" [19].

**Example.** Rust: "Design and build bases to store your loot, defend your
territory" [2]. Rust also raised the fear that "you could be forced to hand
over your key at gunpoint, and be locked out of your own house" [3].

**In our game.** **[today]** Empty surveyed lots (`data/game/base_sites.json`),
2 m grid, Floor / Wall / Door / Roof plus camp pieces built from scratch
(`docs/LOOT_AND_BASE_DESIGN.md` §3). One-tap place, green/red ghost with a
reason. The old plan says "One base, not ten" (`docs/SURVIVAL_DESIGN.md` §4).
**Small change.** Add one short "sealed" cue when a cell becomes enclosed: a
small chime, a warm rim light, a toast "Sealed." That is the moment the house
becomes yours. **[judgment]**

### 4. Mend, don't build

**What it is.** After the first house, the fun is keeping it alive. Repair
before the raid, not just add pieces.

**Why it hooks.** Upkeep keeps the base in your hands every day. It turns
stored loot into a reason to go out again. Project Zomboid's pitch is loot,
"build defences" and delaying death day by day [16]. Project Zomboid reviews
note "every single individual nail counts" [17].

**Example.** Project Zomboid: "You'll invest hours to make agonising progress,
fail almost constantly, and yet still dive straight back in" [17]. DayZ:
"Build a base" in a world with scarce gear [13].

**In our game.** **[today]** Repair restores full HP for half cost
(`repairCostOf`). Golden and Dusk banners forecast the night ("Tonight: N
raiders will hit your base. Get home and repair", `web/siege.js`). A dawn
report says what broke.
**Small change.** Add one line to the dawn report: "Mend before dusk", with
the exact wood and metal cost. Make mend the first thing the player sees each
morning.

### 5. Searching a place is a small gamble

**What it is.** Walk to a marked place. One tap. Loot goes straight into
stock. But the place is loud, and loud wakes Hollows.

**Why it hooks.** Fast reward plus a visible risk. Better places are louder,
so every search is a choice. Scarcity is the core of DayZ's official pitch
[13] and the "how will you die" frame of Project Zomboid [16].

**Example.** DayZ: "Loot and gear are scarce" [13]. Eurogamer on Project
Zomboid: small progress matters because resources are tight [17].

**In our game.** **[today]** Fixed loot places with kind, rarity and noise
radius (`web/loot_director.js`). One-tap search with a 0.4 s ring
(`docs/LOOT_AND_BASE_DESIGN.md` §2). Yard quiet and poor; store loud and rare.
Search noise wakes nearby Hollows.
**Small change.** Show the noise radius as a short pulse on the ground when
the player taps. It teaches risk without a text box. **[judgment]**

### 6. The board is the fun verb

**What it is.** Movement itself feels good and does work: ollie, grind,
speed lines, a clean line through a dead town.

**Why it hooks.** Traversal that is fun to do makes travel into play. GTA III's
review says there is "a great deal of fun to be had by simply exploring the
world around you" and it is fun even if you "eschew the game's intended
mission structure" [11]. GTA V pairs that freedom with a gripping story [9].

**Example.** GTA III review, 9.6/10: exploration alone is fun [11]. GTA V
review, 10/10: freedom plus story [9].

**In our game.** **[today]** Ollie, grind, spin, bail. Skate is quiet and
slow; the car is fast and loud (`docs/SURVIVAL_DESIGN.md` §2). A bail is a
wound, a dropped item and noise.
**Small change.** Add small, controlled juice to ollie and clean landings: a
landing tick, a tiny squash on the board, a dust puff. Use only the small and
medium tiers of the `game-feel` skill. Keep screen shake low.

### 7. A choice with no clean answer

**What it is.** A moment where both options cost something. There is no
"correct" button.

**Why it hooks.** Telltale's postmortem says there are "deliberately no right
or wrong choices" and players must "deal with the fallout" [5]. IGN's 9.3/10
review says the game moves on and adapts to each decision [6].

**Example.** Telltale's The Walking Dead, 9.3/10 on IGN: "you choose, and the
game moves on" [6]. The postmortem states the design rule directly [5].

**In our game.** **[today]** Small choices already exist: stop for one more
loud store or ride home; open the gate to dash in or close it and lock
yourself out; repair the door or build a roof.
**Small change.** Add one dusk choice on the strip: a stranded survivor waves
at the gate. Open the gate (gain a hand, raise upkeep and noise) or ride on
(keep the stock safe). One choice, two lines, no menu tree. **[judgment]**
**[later]** full faction choices.

### 8. Emergent stories from systems, not scripts

**What it is.** Weather, night, raids, noise and the map make events the
designer did not write.

**Why it hooks.** Players retell their own stories. Rust's mix of loss and
ownership produced "really valuable stories" that "were unique and not
scripted" [12]. Rust's design rule is "emergent gameplay… We give them the
tools, they make the world" [3]. DayZ's official page says the story is
"written by facing the unpredictable challenges" with no missions [13].

**Example.** Dean Hall: permadeath plus ownership produced unscripted stories
that players retold [12]. Rust interview: push emergent gameplay and let
players make the world [3].

**In our game.** **[today]** Weather (`web/weather_systems.js`), noise, Hollows
waking on searches, the night raid, the dawn report, daylight banded by
vehicle. A storm can stop the bike run home.
**Small change.** Add one short dawn report headline named from the night's
events: "Rain held the Hollow off — the gate held." One sentence.

### 9. Night changes the rules

**What it is.** After dusk the same town is a different game: more danger,
longer noise, worse visibility.

**Why it hooks.** A second mood keeps the loop from flattening. DayZ's update
ties smoother day-night transitions to immersion [15]. Project Zomboid's page
builds on "Day turns to night" [16].

**Example.** DayZ Update 1.23: smoother day-night transition "help make you
feel more immersed in the environment" [15]. Project Zomboid: night brings
faltering electricity and migrating hordes [16].

**In our game.** **[today]** Night starts at 0.8. The Hollow swarm wakes.
Search noise reaches farther at night. Night raids hit on cadence nights. The
day/night presets drive light (`web/daynight.js`).
**Small change.** Show a clear "out after dark" state in the HUD: time to
dawn and nearest threat distance. Keep night short and readable on a phone.
**[judgment]**

### 10. Progress you can see on a map you learn

**What it is.** The same real town every day. You learn the good houses, the
quiet route, the loud store, the shortcut rail.

**Why it hooks.** Mastery makes the player feel smart. GTA III rewards
exploring and playing outside the mission path [11]. GTA Online keeps players
through structured activities inside a varied open world [10]. Rust's tools
let players make their own rules and plans [2][3].

**Example.** GTA Online review, 7/10: "it's the structured activities that
will keep me coming back" inside the open world [10]. GTA III: fun by simply
exploring [11].

**In our game.** **[today]** Fixed place IDs so the player learns the good
houses (`docs/LOOT_AND_BASE_DESIGN.md` §2). Real Rogersville map. Vehicles
open farther rings by day. Landmarks and blueprint POIs
(`docs/LANDMARKS_BLUEPRINT_POIS.md`).
**Small change.** Mark a place the player has searched before with a tiny
check on its stake in the world. No full map markers, so the exploration rule
stays whole.

---

## The 3 things that would kill our fun

### 1. Friction before the verb

If it takes a hold, a second screen or a tiny tap target to search or place a
piece, the phone player stops doing the fun thing. The old 1.2 s hold, the
double-tap gate and the Take button were removed for this reason
(`docs/LOOT_AND_BASE_DESIGN.md` §2, §3).

**Avoid.** Keep one tap per action, 44 px or bigger targets, a 0.4 s search
ring, no confirm dialogs. In review, any new prompt that adds a second screen
or a long press needs a strong reason.

### 2. Punishment with no comeback

Losing everything in one night kills the will to rebuild. The pacing audit
found real death spirals: a gate one-shot at Day 16 (S=9, 135 damage vs 120
HP), and a breach repair bill larger than the 3-day wood income
(`docs/SURVIVAL_PACING_AUDIT.md` §3). The audit's own fixes are to cap raid
strength at 7 and to order loot so early wood is not starved.

**Avoid.** Never one-shot a full-HP gate. Always show the raid forecast before
dusk. Keep the dawn report with a clear repair path. Never total-wipe at
dawn. Make every loss leave a way back. Fix the audit's constants before
tuning raids harder.

### 3. A flat, unreadable world

If every place pays the same, every route is the same, or the player cannot
see where to go or what is risky, runs become chores. GTA Online's review
names variety of things to do as its greatest asset [10]. Project Zomboid
keeps tension through scarcity and changing conditions [16]. Empty calm is as
bad as wall-to-wall danger. **[judgment]**

**Avoid.** Keep three clear place tiers (quiet/poor to loud/rare). Keep the
60 m amber stake glow and the 2.5 m prompt. Keep the Dusk warning loud. Use a
sawtooth pace: pressure, then a calm base phase and dawn report. When adding
story and missions, do not fill the quiet with chatter; give the quiet a job
(mend, plan the next run, read the forecast).

---

## Rule for story and missions (follow-up)

Story, missions and factions must **add to drivers 1–10, not replace them**.
DayZ shows a game can hold a large audience with no missions at all [13][14];
GTA shows that missions work best on top of a free sandbox [9][11]. Every
mission must still use the run, the board, the base or a hard choice.
**[judgment]** If a mission can be solved without the clock, the loot risk or
the board, it does not belong in this game.

---

## Uncertainties

- Some figures come from company statements and filings, not an independent
  audit: Rust's 16M copies [1], GTA V's 200M units [8], Telltale's revenue
  [7], Project Zomboid's 2M players [18].
- The ranking is my judgment. No source ranks these drivers against each
  other.
- DayZ's store text was read from indexed official English page text because
  the page is age-gated.
- Code facts were checked by file and symbol at `5a0e784` and not re-run in a
  browser. Pacing numbers are analytic only (`docs/SURVIVAL_PACING_AUDIT.md`).
- The dusk choice (driver 7), the dawn headline (driver 8), the noise pulse
  (driver 5) and the HUD risk number (driver 1) are proposals. They need
  owner sign-off before any code work.

---

## Sources

1. Facepunch, "10 Years of Rust", 7 Dec 2023 (16M copies sold, 244k peak players). https://rust.facepunch.com/rust10
2. Facepunch Studios, official Rust store page. https://store.steampowered.com/app/252490/Rust/
3. Andy Kelly, PC Gamer, Rust interview, 8 Jan 2014. https://www.pcgamer.com/rust-interview/
4. Kris Graft, Game Developer, "The Rust Diaries", 12 Feb 2014. https://www.gamedeveloper.com/design/the-rust-diaries-letting-go-of-structure-in-video-games
5. Kevin Bruner, Game Developer, classic postmortem: Telltale Games' The Walking Dead (Game Developer Magazine, Mar 2013; reposted 25 Oct 2024). https://www.gamedeveloper.com/design/classic-postmortem-telltale-games-the-walking-dead-2012
6. Greg Miller, IGN, The Walking Dead: The Game review, 12 Dec 2012 (9.3/10). https://www.ign.com/articles/2012/12/12/the-walking-dead-the-game-review
7. Skybound Holdings, SEC Form C-AR, 1 May 2026 ($300M revenue, 80M episodes). https://www.sec.gov/Archives/edgar/data/1867925/000119312526198934/d146052dex99.pdf
8. Take-Two Interactive, Q4 FY2024 earnings call, 15 May 2024 (200M units, audience growth). https://ir.take2games.com/static-files/11d85d6a-d00f-43ac-a2a1-070937d92286
9. Keza MacDonald, IGN, Grand Theft Auto V review, 16 Sep 2013 (10/10). https://www.ign.com/articles/2013/09/16/grand-theft-auto-v-review
10. Carolyn Petit, GameSpot, Grand Theft Auto Online review, 11 Oct 2013 (7/10). https://www.gamespot.com/reviews/grand-theft-auto-online-review/1900-6415473
11. Jeff Gerstmann, GameSpot, Grand Theft Auto III review, 24 Oct 2001 (9.6/10). https://www.gamespot.com/reviews/grand-theft-auto-iii-review/1900-2820025/
12. Christian Nutt, Game Developer, Dean Hall on DayZ interview, 24 May 2013. https://www.gamedeveloper.com/design/dean-hall-discusses-i-dayz-i-s-development-process
13. Bohemia Interactive, official DayZ store page. https://store.steampowered.com/app/221100/DayZ/
14. Vikki Blake, Eurogamer, DayZ 500k concurrent players, 25 Oct 2024. https://www.eurogamer.net/10-years-in-dayz-just-hit-a-new-record-of-500k-concurrent-players
15. DayZ team, official DayZ Update 1.23, 7 Nov 2023. https://dayz.com/article/game-update/DayZ-Update-1-23
16. The Indie Stone, official Project Zomboid store page. https://store.steampowered.com/app/108600/Project_Zomboid
17. Dan Whitehead, Eurogamer, Project Zomboid alpha review, 13 Jan 2014. https://www.eurogamer.net/project-zomboid-alpha-review
18. Simon Carless, GamesIndustry.biz, The Indie Stone interview, 24 Jan 2022 (over 2 million players). https://www.gamesindustry.biz/how-project-zomboid-made-23x-its-normal-sales-numbers
19. Undead Labs, official State of Decay page (half a million paid downloads in first week). https://www.undeadlabs.com/state-of-decay
20. Leif Johnson, GameSpot, State of Decay review, 29 Sep 2013 (8/10). https://www.gamespot.com/reviews/state-of-decay-review/1900-6410413/
