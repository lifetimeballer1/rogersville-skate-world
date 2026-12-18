# Fun core — what makes the moment-to-moment play good

Status: design note, 2026-12-18. No game code changes.
Purpose: lock what makes *Rogersville: After the Quiet* fun before story and
missions are added.

Grounding in this repo (read 2026-12-18, HEAD `d57ed68`):

- `docs/SURVIVAL_DESIGN.md` — loop, map scale, ten-day curve.
- `docs/SURVIVAL_PACING_AUDIT.md` — clock, route times, raid solvency.
- `docs/LOOT_AND_BASE_DESIGN.md` — one-tap loot, places, house pieces, tiers.
- `docs/OBJECTIVES_DAYGATING_SPEC.md` — objective chain and vehicle gates.
- `docs/LANDMARKS_BLUEPRINT_POIS.md` — landmarks and blueprint POIs.
- Code facts: day length 240 s / 300 s / 120 s (`web/game.js` `dayLengthFor`),
  night at 0.8 of the day (`SWARM_NIGHT_AT`), loot places with noise radius
  (`web/loot_director.js`), live night raiders (`web/night_raid.js`), weapons
  (`web/weapons.js`), repair and mend (`web/game.js` `repairSelectedPiece`),
  base from an empty lot (`web/base_house.js`, `web/base_build.js`).

Labels in this doc: **[today]** = exists in code; **[small]** = a small change,
not built yet; **[later]** = belongs after story work.

---

## Why players stay in these games (evidence)

- **Rust** holds players because the player writes the story and loss is real.
  Garry Newman: "You should be fearful of others. That is the whole point. This
  is a game where the player makes their own story" [1]. A player diary: "Got
  raided in the middle of the night… There's really no safety net in this game"
  [2]. Players say "the loot feels real when you lose it" [3].
- **DayZ** holds players through permadeath and tension. Dean Hall: permadeath
  "gave you a sense of value, because you could lose something" joined with
  ownership [4]. He also notes players "can be running around for an hour and
  have nothing happen. Yet their heart's pumping" [5]. A review: "the more you
  hoard, the more nerve-racking the game becomes" [6]. Finding one good item
  changes the whole mood [7].
- **Telltale's The Walking Dead** holds players through hard choices, not big
  branches. "There are deliberately no right or wrong choices" [10]. Eurogamer:
  "It's not the consequence that matters – it's the choice itself that's
  interesting… often under time pressure" [12].
- **Project Zomboid** sells lingering scarcity and the day cycle: survivors
  "must loot houses, build defences and do their utmost to delay their
  inevitable death day by day"; "Day turns to night" [13]. Scarcity pushes
  players into systems play [14].
- **State of Decay** holds on permadeath, scavenging tension and the base as
  identity. Undead Labs: "Your base is your story" and "Losing someone should
  hurt, not feel unfair" [15]. Polygon on the scavenging run: "tightly-drawn
  tension of permanent character death hanging over it" [16]. GameSpot notes
  the early sweat fades once you are safe [18].
- **GTA** holds on sandbox freedom plus authored missions. The series mixes
  "story, side-missions and sand box freedom" [20]. Players form their own
  narratives that "take them a considerable distance from the main narrative"
  [21], and free-form sandbox play is the real draw for many [22].

Common thread: **the fun is in the run, the risk of losing the haul, and the
small place you make yours.** Story and missions must sit on top of that, not
replace it.

---

## Top 10 fun drivers (ranked)

### 1. The haul you can lose

**What it is.** What you carry is at risk until you bank it. Death or lateness
takes something from you.

**Why it hooks.** Value comes from possible loss. Tension stays high even when
nothing is happening [4][5][6].

**Example.** DayZ: "the more you hoard, the more nerve-racking the game
becomes… it makes death mean something" [6]. Rust: "the loot feels real when
you lose it" [3].

**In our game.** **[today]** The day clock ends at 0.8 (night/dusk). The old
plan takes 50% of carried loot at 0:00 and 15 health
(`docs/SURVIVAL_DESIGN.md` §3). Bails drop loot. Night raiders steal from
Storage (`web/night_raid.js`). Base repair is half cost
(`repairCostOf`).
**Small change.** Show the haul value on the HUD and the risk next to it:
what you lose if the clock hits night. One number, always visible.

### 2. The run out and the ride home

**What it is.** A fixed safe window. You choose how far to go and when to turn
back.

**Why it hooks.** A clear deadline makes every stop a decision. DayZ's tension
comes from scarcity plus the ride out [7]. State of Decay keeps the run home
dangerous [16].

**Example.** State of Decay: "Every journey away from home to secure materials
has the sort of tightly-drawn tension of permanent character death hanging
over it" [16].

**In our game.** **[today]** `dayLengthFor`: 240 s Day 1, 300 s Days 2–4,
120 s Day 5+. Skate cruise is 5.82 m/s, so map access is speed
(`docs/SURVIVAL_PACING_AUDIT.md`). Vehicles unlock by day
(`docs/OBJECTIVES_DAYGATING_SPEC.md`).
**Small change.** Keep the Dusk and Golden warnings loud on the phone (big
banner plus sound and a clock colour). The audit shows the Day-1 margin is
thin, so the warning is the fair warning.

### 3. Building your own place from an empty lot

**What it is.** You turn bare ground into a sealed house with your own hands.

**Why it hooks.** Ownership makes loss matter [4]. The base becomes the story
you tell about your run [15].

**Example.** Undead Labs: "Your base is your story"; the longest community
threads are base layouts and defenses [15].

**In our game.** **[today]** Empty surveyed lots (`data/game/base_sites.json`),
2 m grid, Floor / Wall / Door / Roof plus camp pieces built from scratch
(`docs/LOOT_AND_BASE_DESIGN.md` §3). One-tap place, green/red ghost with a
reason.
**Small change.** Add one tiny "home" cue when a cell becomes enclosed: a
short chime, a warm rim light, a toast "Sealed." That is the moment the house
becomes yours.

### 4. Mend, don't build

**What it is.** After the first house, the fun is keeping it alive. Repair
before the raid, not just add pieces.

**Why it hooks.** Upkeep keeps the base in your hands every day. It turns
stored loot into a reason to go out again [13][15]. It also turns routine into
tension when a raid is forecast.

**Example.** Project Zomboid's core pitch: "loot houses, build defences and do
their utmost to delay their inevitable death" day by day [13]. State of Decay
lets stored supplies be lost while you are away [17].

**In our game.** **[today]** Repair restores full HP for half cost
(`repairCostOf`). Golden and Dusk banners forecast the night ("Tonight: N
raiders… Get home and repair", `web/siege.js`). Dawn report says what broke.
**Small change.** On the dawn report, add one line: "Mend before dusk" with
the exact repair cost in wood and metal. Make mend the first thing the player
sees each morning.

### 5. Searching a place is a small gamble

**What it is.** Walk to a marked place. One tap. The loot goes straight into
stock. But the place is loud, and loud wakes Hollows.

**Why it hooks.** Fast reward plus a visible risk. The better places are
louder, so every search is a choice, not a chore. One good find changes your
mood [7].

**Example.** DayZ: "The instant you find something good… the whole atmosphere
changes" [7]. State of Decay: searching a house is tense because noise draws
the horde [19].

**In our game.** **[today]** Fixed loot places with kind, rarity and noise
radius (`web/loot_director.js`). One-tap search with a 0.4 s ring
(`docs/LOOT_AND_BASE_DESIGN.md` §2). Yard quiet and poor; store loud and rare.
Noise wakes nearby Hollows.
**Small change.** Show the noise ring as a short pulse on the ground when the
player taps. It teaches the risk without a text box.

### 6. The board is the fun verb

**What it is.** Movement itself feels good and does work: ollie, grind,
speed lines, a clean line through a dead town.

**Why it hooks.** Traversal that is fun to do makes the boring parts
(traveling) into play. GTA's sandbox holds because moving and messing about
is fun on its own [22].

**Example.** GTA: players get "all sorts of opportunities to invent your own
entertainment if the main quest didn't seem that appealing" [20].

**In our game.** **[today]** Ollie, grind, spin, bail. Skate is quiet and
slow; car is fast and loud (`docs/SURVIVAL_DESIGN.md` §2). Bail is a wound,
a dropped item and noise.
**Small change.** Give the ollie and clean landings small, already-planned
juice: a landing tick, a tiny squash on the board, a dust puff. Use the
`game-feel` small and medium tiers only. Keep the shake low.

### 7. A choice with no clean answer

**What it is.** A moment where both options cost something. There is no
"correct" button.

**Why it hooks.** Players remember the choice, not the branch [10][12]. It
works under time and survival pressure.

**Example.** Telltale's The Walking Dead: "I had to pick between a terrible
thing and a different terrible thing" [11]; the choice itself is the fun [12].

**In our game.** **[today]** Small choices already exist: stop for one more
loud store or ride home; open the gate to dash in or close it and lock
yourself out; repair the door or build a roof.
**Small change.** Add one dusk choice on the strip: a stranded survivor waves
at the gate. Open the gate (gain a hand, raise upkeep and noise) or ride on
(keep your stock safe). One choice, two lines, no menu tree. It fits the
"people" tone without building a dialogue system. **[later]** full faction
choices.

### 8. Emergent stories from systems, not scripts

**What it is.** Weather, night, raids, noise and the map make events the
designer did not write.

**Why it hooks.** Players retell their own stories. Rust and DayZ build their
communities on unscripted stories [1][4]. GTA players tell mission stories
that drift from the script [21].

**Example.** Rust: "no 2 wipes are the same… the player makes their own story"
[1][3]. DayZ: stories were "unique and not scripted" and got retold on forums
[4].

**In our game.** **[today]** Weather (`web/weather_systems.js`), dread cues
(`web/dread.js`), noise, Hollows waking on searches, the night raid, the
dawn report, daylight banded by vehicle. A storm can cancel the bike on the
run home.
**Small change.** Add a short dawn report headline that names one thing that
happened: "Rain held the Hollow off — the gate held." Generated from the
night's events, one sentence.

### 9. Night changes the rules

**What it is.** After dusk the same town is a different game: more danger,
longer noise, worse visibility.

**Why it hooks.** A second mood keeps the loop from flattening. DayZ players
describe night as both the scariest and the most dramatic time [8][9].
Project Zomboid builds its pitch on day turning to night [13].

**Example.** DayZ players: "traveling alone at night is creepy; it gets my
adrenaline pumping" and dusk mixes with weather to add drama [8][9].

**In our game.** **[today]** Night starts at 0.8. The Hollow swarm wakes.
Search noise is longer at night. Night raids hit on cadence nights. Day/night
presets already drive light (`web/daynight.js`).
**Small change.** Add a visible "you are out after dark" state to the HUD
(timer to dawn plus the nearest threat distance). Keep night short and
readable on a phone.

### 10. Progress you can see on a map you learn

**What it is.** The same real town every day. You learn the good houses, the
quiet route, the loud store, the shortcut rail.

**Why it hooks.** Mastery makes the player feel smart. The world feels real,
so the stories feel real [3]. Open-world games hold because knowing the map
is a reward in itself [22].

**Example.** Project Zomboid players form routes and habits around fixed
places. GTA's sandbox reward is knowing the city well enough to improvise
[20][22].

**In our game.** **[today]** Fixed place IDs (the player learns the good
houses) (`docs/LOOT_AND_BASE_DESIGN.md` §2). Real Rogersville map. Vehicles
open farther rings by day. Landmarks and blueprint POIs
(`docs/LANDMARKS_BLUEPRINT_POIS.md`).
**Small change.** Mark a place the player has searched before with a tiny
check on its stake in the world, so memory has a visible echo. No full map
markers (keeps the exploration rule).

---

## The 3 things that would kill our fun

### 1. Friction before the verb

If it takes a hold, a second screen or a tiny tap target to search or place a
piece, the phone player stops doing the fun thing. The old 1.2 s hold, the
double-tap gate and the Take button were removed for this reason
(`docs/LOOT_AND_BASE_DESIGN.md` §2, §3).

**Avoid.** Keep one tap per action, 44 px or bigger targets, a 0.4 s search
ring, no confirm dialogs. Guard these in review: any new prompt that adds a
second screen or a long press needs a strong reason.

### 2. Punishment with no comeback

Losing everything in one night kills the will to rebuild. The pacing audit
found real death spirals: a gate one-shot at Day 16 (S=9, 135 damage vs 120
HP), and a breach repair bill larger than the 3-day wood income
(`docs/SURVIVAL_PACING_AUDIT.md` §3). The audit's own fix is to cap raid
strength at 7 and sort loot so early wood is not starved.

**Avoid.** Never one-shot a full-HP gate. Always show the raid forecast before
dusk. Keep the dawn report with a clear repair path. Never total-wipe at dawn.
Make every loss leave a way back. Fix the audit's constants before tuning
raids harder.

### 3. A flat, unreadable world

If every place pays the same, every route is the same, or the player cannot
see where to go or what is risky, runs become chores. State of Decay's own
reviewers say late-game safety makes the game less interesting [18]. Empty
calm is as bad as wall-to-wall danger.

**Avoid.** Keep three clear place tiers (quiet/poor to loud/rare). Keep the
60 m amber stake glow and the 2.5 m prompt. Keep the Dusk warning loud. Use a
sawtooth pace: pressure, then a calm base phase and dawn report. When adding
story and missions, do not fill the quiet with chatter; give the quiet a job
(mend, plan the next run, read the forecast).

---

## Rule for story and missions (follow-up)

Story, missions and factions must **add to drivers 1–10, not replace them**.
Every mission must still use the run, the board, the base or a hard choice.
If a mission can be solved without the clock, the loot risk or the board, it
does not belong in this game.

---

## Uncertainties

- Evidence is design-intent and player/review testimony [1]–[22]. No source
  gives retention numbers. Treat rankings as judgment, not measurement.
- Code facts checked on HEAD `d57ed68` by file and symbol. Exact current
  constants for loot noise, draws and phone layout were not re-measured here;
  the pacing audit numbers are analytic only (`docs/SURVIVAL_PACING_AUDIT.md`).
- Some Reddit thread dates come from search results and were not checked live.
- The dusk choice (driver 7) and the dawn headline (driver 8) are proposals.
  They need owner sign-off before any code work.

---

## Sources

1. Garry Newman, "The Story of Rust", 21 Jun 2013. https://garry.net/posts/2013/06/21/the-story-of-rust
2. Game Developer, "The Rust Diaries", 12 Feb 2014. https://www.gamedeveloper.com/design/the-rust-diaries-letting-go-of-structure-in-video-games
3. Reddit r/playrust, "What makes Rust so replayable?", 2 Mar 2025. https://www.reddit.com/r/playrust/comments/1j1f56j/what_makes_rust_so_replayable
4. Game Developer, Dean Hall on DayZ, 24 May 2013. https://www.gamedeveloper.com/design/dean-hall-discusses-i-dayz-i-s-development-process
5. PC Gamer, Dean Hall DayZ interview, 16 May 2012. https://www.pcgamer.com/day-z-interview-how-zombies-arma-2-created-gamings-best-story-machine/
6. PC Gamer, DayZ review, 21 Dec 2018. https://www.pcgamer.com/dayz-review
7. Rock Paper Shotgun, DayZ impressions, 20 Dec 2013. https://www.rockpapershotgun.com/impressions-dayz
8. Steam Discussion, DayZ night stress, 21 Jul 2019. https://steamcommunity.com/app/221100/discussions/0/1644295067078991248
9. Steam Discussion, DayZ dusk/dawn, 15 Jun 2021. https://steamcommunity.com/app/221100/discussions/0/5691968038977444121
10. Game Developer, classic postmortem: Telltale Games' The Walking Dead (2012; reposted 25 Oct 2024). https://www.gamedeveloper.com/design/classic-postmortem-telltale-games-the-walking-dead-2012
11. Giant Bomb, "The Walking Dead's Faces of Death" Part 1. https://giantbomb.com/articles/the-walking-deads-faces-of-death-part-1
12. Eurogamer, The Walking Dead review, 22 Nov 2012. https://www.eurogamer.net/the-walking-dead-review
13. Steam store page, Project Zomboid. https://store.steampowered.com/app/108600/Project_Zomboid
14. Reddit r/projectzomboid, loot distribution, 27 Jan 2026. https://www.reddit.com/r/projectzomboid/comments/1qocpx0/how_has_everyones_experience_with_loot/
15. Undead Labs, "2026 Year in Review". https://www.stateofdecay.com/undead-labs-2026-year-in-review/
16. Polygon, State of Decay review, 5 Jun 2013. https://www.polygon.com/2013/6/5/4399636/state-of-decay-review-city-on-the-hill
17. GameSpot, State of Decay review, 19 Jun 2013. https://www.gamespot.com/reviews/state-of-decay-review/1900-6410413/
18. GameSpot, State of Decay Year One review, 24 Apr 2015. https://www.gamespot.com/reviews/state-of-decay-year-one-survival-edition-review/1900-6416116
19. IGN, State of Decay review, 4 Jun 2013. https://www.ign.com/articles/2013/06/05/state-of-decay-review
20. The Guardian, Dan Houser interview, 13 Sep 2013. https://www.theguardian.com/technology/gamesblog/2013/sep/13/grand-theft-auto-5-dan-houser
21. David Miller, "The Accidental Carjack", Game Studies 8(1), 2008. https://gamestudies.org/0801/articles/miller
22. Google "Culture & Trends Report: Grand Theft Auto" (secondary context). https://services.google.com/fh/files/misc/tr26-gta-trends-report.pdf
