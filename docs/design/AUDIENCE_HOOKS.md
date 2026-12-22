# Audience hooks — who plays *Rogersville: After the Quiet*, and why

Status: **design research, no game code.** Rewritten 2026-12-18 for the owner.
Question: what captures the audience for a phone-first, browser survival game
with skateboards, guns, a base, loot, the Hollow and raiders, drawn in a
Telltale comic ink-and-paint style?

**Source rule.** This version uses only these source types: official publisher
or developer statements, developer talks and postmortems, published
interviews, named-outlet reviews and news, and published browser or mobile
game data reports. It uses **no Reddit posts and no forum posts**. Fan
trackers, wikis and player-post sites are not used.

**Labels.** `[E]` means evidence from one of those sources (number, date, link).
`[G]` means a fact from our repo. `[J]` means my judgment, not a measured
result.

## Goal

Find the people who would play this game in a phone browser, and name the
hooks that make them stay for day 1, day 2 and day 10.

## Plan

1. Read our design docs (README, survival design, shell design, photo
   challenge, balance, pacing, VFX).
2. Collect evidence from allowed sources only for Rust, Telltale's *The
   Walking Dead*, GTA V / GTA Online, and published browser-game data reports.
3. Turn that into: core audience, 3 player types, the 4 "why" questions, the
   first 5 minutes / hour / weekend, 10 hooks we can build, and 5 first-minute
   killers.

## Evidence base

### Rust (Facepunch)

| Source | What it says | Use |
|---|---|---|
| Facepunch, "10 Years Of Rust", 7 Dec 2023 ([link](https://rust.facepunch.com/news/10-years-of-rust)) | Rust sold **over 16 million copies** in ten years (not counting console); monthly updates for ten years `[E]` | A survival game can hold a large audience for years. |
| Facepunch, "Surviving 12 Years", 1 Jan 2026 ([link](https://rust.facepunch.com/news/surviving-12-years)) | In 2025: peak **259,646** concurrent players on Steam, **>450M** game sessions, **>5.8M** unique players, **>700M** hours played; monthly updates continue `[E]` | Many short sessions from a large player base. |
| Game Developer, 10 Jan 2022 ([link](https://www.gamedeveloper.com/business/rust-has-surpassed-12-million-sales)) | **12,481,079 copies** sold by end of 2021; **267,211** peak concurrent players that year, from Facepunch's own post `[E]` | Growth in player count over time. |
| PC Gamer review, 19 Feb 2018 ([link](https://www.pcgamer.com/rust-review)) | **80/100**: "one of the cruellest games on Steam, and that's what makes it so compelling… rife with betrayal, cruelty and greed" `[E]` | Players value risk and loss, not comfort. |
| IGN review, 24 Feb 2018 ([link](https://www.ign.com/articles/2018/02/24/rust-review)) | **7/10**: "Survival… is often unfair, but its combination of crafting, exploration, and combat is unlike any other" `[E]` | Mixed scores: the loop is strong, the rough edges are real. |
| GameSpot review, 17 Feb 2018 ([link](https://www.gamespot.com/reviews/rust-review-life-is-fleeting/1900-6416858/)) | **3/10**: "progression is tedious and can be stripped away at any given time" `[E]` | Loss is also Rust's main critic complaint. |
| PC Gamer, 4 Jan 2021 ([link](https://www.pcgamer.com/rust-tops-a-million-peak-viewers-on-twitch-thanks-to-dozens-of-big-time-streamers/)) | Over **1 million viewers** watched Rust on Twitch on 3 Jan 2021 `[E]` | Streamers create a step change in reach. |
| GamesIndustry.biz, 5 Jan 2021 ([link](https://www.gamesindustry.biz/rust-reaches-new-peak-concurrent-user-count-seven-years-after-debut)) | Twitch viewership was "now past one million… Prior to December 2020, it was more often less than 100,000" `[E]` | The spike came from a streamer event, not a new game. |
| GameSpot, 5 Jan 2021 ([link](https://www.gamespot.com/articles/rust-is-seeing-a-massive-resurgence-thanks-to-big-name-streamers/1100-6485896)) | Over 1 million Twitch viewers on 3 Jan 2021 and a new Steam peak of **135,000** concurrent players `[E]` | Watching turned into playing the same week. |
| The Loadout interview with Maurino "Helk" Berry, 27 Jan 2021 ([link](https://www.theloadout.com/rust/twitch-rise-interview)) | "after OfflineTV got involved and showcased Rust, then more streamers joined, our existing players got really involved" `[E]` | Streamers pulled in both new and existing players. |

### Telltale's *The Walking Dead*

| Source | What it says | Use |
|---|---|---|
| Telltale press release, 17 May 2012 ([link](https://www.prnewswire.com/news-releases/one-million-episodes-of-telltale-games-the-walking-dead-sold-in-first-two-weeks-151855765.html)) | **1 million episodes** sold in the first two weeks `[E]` | Choice-driven story sells on word of mouth. |
| GameSpot, 9 Jan 2013 ([link](https://www.gamespot.com/articles/telltales-the-walking-dead-sells-85-million-episodes/1100-6402072)) | **8.5 million episodes** sold and over **$40M** revenue, citing Telltale's CEO `[E]` | Fast growth in under a year. |
| Telltale press release, 27 Aug 2014 ([link](https://www.prnewswire.com/news-releases/telltales-critically-acclaimed-the-walking-dead-season-two-comes-to-gripping-conclusion-272859381.html)) | **Over 33 million episodes** sold worldwide; 90+ Game of the Year awards `[E]` | |
| GamesBeat, 28 Jan 2025, citing Skybound ([link](https://gamesbeat.com/the-walking-dead-games-hit-1b-in-revenue-and-the-netflix-show-hits-1-3b-viewing-hours-in-2023/)) | Definitive Series: **80 million episodes** sold, **over $300M** revenue; all TWD games over **$1B** `[E]` | Long-tail franchise value. |
| IGN review, 12 Dec 2012 ([link](https://www.ign.com/articles/2012/12/12/the-walking-dead-the-game-review)) | **9.3/10**: "demands to be experienced" `[E]` | Critics valued the story. |
| Eurogamer review, 22 Nov 2012 ([link](https://www.eurogamer.net/the-walking-dead-review)) | "never a game about battling zombies. It's about negotiating human relationships when they're strained to breaking point" `[E]` | People matter more than monsters. |
| Giant Bomb review, 26 Nov 2012 ([link](https://www.giantbomb.com/reviews/the-walking-dead-review)) | **5/5**: "Lee Everett is as completely realized a playable protagonist as I can ever remember playing" `[E]` | A strong character sells the story. |
| GDC 2013 panel, reported by Polygon, 1 Apr 2013 ([link](https://www.polygon.com/2013/4/1/4171960/telltale-players-choice-carley-doug-walking-dead)) | **75%** of players saved Carley and **25%** saved Doug; the writers explained why `[E]` | Players compare their choice with others. |
| GamesBeat, 15 Aug 2012 ([link](https://gamesbeat.com/telltale-games-the-walking-dead-statistics-trailer)) | Telltale's choice-statistics trailer: **87%** waited instead of shooting, **85%** chopped the leg, **80%** spared Andy; marketing lead: "the majority of people will try to do the 'right' thing" `[E]` | Choice percentages are a marketing tool. |
| Game Developer, Telltale postmortem, 2012 ([link](https://www.gamedeveloper.com/design/classic-postmortem-telltale-games-the-walking-dead-2012)) | End-of-episode choice statistics turned a single-player game into "a platform for social commentary" and drove discussion `[E]` | Choice stats create conversation. |
| Polygon, 18 Jun 2026 ([link](https://www.polygon.com/games-like-walking-dead-telltale)) | The choice-driven structure "made the series a fast favorite of gaming YouTubers… full-series playthroughs showing their reactions" `[E]` | Story games are watchable content. |

### GTA V / GTA Online (Rockstar / Take-Two)

| Source | What it says | Use |
|---|---|---|
| Take-Two Q2 FY2027 results, 9 Nov 2026 ([link](https://ir.take2games.com/static-files/a45ff316-72c4-4255-b123-aace2e41ad1a)) | GTA V **nearly 235 million units** sold; series nearly 480 million; GTA V reached $1B in retail sales faster than any entertainment release in history `[E]` | Huge reach. |
| The Verge, 24 Apr 2025 ([link](https://www.theverge.com/news/655394/gta-5-most-watched-twitch-game-gta-vi)) | GTA V was Twitch's **most-watched game of 2024**, over **1.4 billion hours** watched `[E]` | Open-world games are top streaming content. |
| Rockstar Newswire, 11 Aug 2023 ([link](https://www.rockstargames.com/newswire/article/8971o8789584a4/roleplay-community-update)) | Cfx.re, the team behind FiveM and RedM roleplay communities, officially joined Rockstar `[E]` | Roleplay is a core part of GTA now. |
| PC Gamer, 11 Aug 2023 ([link](https://www.pcgamer.com/rockstar-buys-the-makers-of-the-gta-online-fivem-mod-it-banned-8-years-ago/)) | FiveM "had a peak of nearly 270,000 concurrent players in February 2023, almost double the number of people playing unmodded GTA 5 on Steam" `[E]` | Players build their own stories in the game. |
| Take-Two Q2 FY2027 call, 9 Nov 2026 ([link](https://ir.take2games.com/static-files/a45ff316-72c4-4255-b123-aace2e41ad1a)) | Rockstar unveiled nopixel V; players could earn GTA Online items by watching select roleplay streamers on Twitch; management said "hundreds of thousands of people" engage with GTA through roleplay, including watching `[E]` | Watching and playing feed each other. |
| Take-Two Q3 FY2024 call, 8 Feb 2024 ([link](https://ir.take2games.com/static-files/c54c669f-05f9-414c-9be6-484c38d6bbf9)) | The Chop Shop holiday update "captured the highest number of active users in several years, including the largest-ever increase in new GTA Online accounts" `[E]` | Regular updates bring players back. |
| IGN review, 16 Sep 2013 ([link](https://www.ign.com/articles/2013/09/16/grand-theft-auto-v-review)) | **10/10**: "Preposterously enjoyable, breathtaking in scope and bitingly funny" `[E]` | The sandbox is the draw. |
| GameSpot review, 16 Sep 2013 ([link](https://www.gamespot.com/reviews/grand-theft-auto-v-review/1900-6414475/)) | **9/10**: "outstanding, multilayered heists" and a "huge, gorgeous, varied open world" `[E]` | |
| Polygon re-review, 28 Jul 2022 ([link](https://www.polygon.com/reviews/23281268/)) | Eleven years later, GTA 5 "feels like an infrastructural flavor in gaming… showing up to comfort you wherever you might want to play it" `[E]` | A familiar place pulls people back. |

### Browser and mobile game data

| Source | What it says | Use |
|---|---|---|
| Poki, "The 2026 State of Web Gaming", 25 Jun 2026 ([report](https://poki.com/blog/state-of-web-gaming-report-2026), [PDF](https://hub.poki-cdn.com/The_2026_State_of_Web_Gaming_Report_4ee6fdc260.pdf)) | Survey of 2,000 web gamers and 400 developers (May 2026). Poki has **100M+ monthly active players in 2026**, up from 10M in 2020 `[E]` | The browser audience is large. |
| Poki, "2025 at Poki: A Year in Review", 3 Dec 2025 ([link](https://poki.com/blog/2025-at-poki-a-year-in-review)) | **625M players**, **11.1B gameplays** in 2025 `[E]` | Huge volume of short plays. |
| Google × Newzoo, "A playbook for winning with H5 gamers", 24 Aug 2026 ([link](https://newzoo.com/reports/a-playbook-for-winning-with-h5-gamers)) | Survey of 7,000+ people in 7 regions: **46%** of online consumers aged 13–55 play H5 games monthly (~60% of 13–20s); **83%** play on a smartphone; **45%** start with a web search, **23%** go directly to a known portal; over half would follow a removed game to another site; top reasons to play: no download (25%), no pay or register (23%) `[E]` | Who plays, how they find games, and why they choose browser. |
| Poki blog, 16 May 2026 ([link](https://poki.com/blog/what-makes-high-quality-browser-game)) | *Stickman Hook*: WebGL 40 MB, median load 29.5 s → **50%** conversion to play; HTML5 rebuild 6 MB, 3.7 s → **72%** (+22 points). First 10–20 seconds decide `[E]` | Load time is conversion. |
| Poki developer requirements ([link](https://developers.poki.com/guide/requirements-quality)) | Players tend to move to another game if loading takes **more than 10 seconds**; Poki recommends ≤5 MB initial and ≤8 MB total `[E]` | Our hard load budget. |
| Poki blog, 11 Nov 2024 ([link](https://poki.com/blog/how-we-made-cannon-clash-load-fast-and-boosted-conversion)) | *Cannon Clash*: 2.4 MB and 76 requests → **81%** conversion to play; Poki calls >70% solid and >80% exceptional `[E]` | Small, fast loads convert best. |
| Poki 2026 report ([link](https://poki.com/blog/state-of-web-gaming-report-2026)) | **46%** of web gamers stopped playing a mobile game because it took too long to open; **28%** because the download was too large; **37%** play multiple times a day, **86%** at least a few times a week; most common session **11–20 minutes**; **80%** play at home relaxing, **34%** on short breaks, **22%** commuting, **15%** at school or work; **90%** multitask; **62%** downloaded or bought a game after first playing it on the web `[E]` | Session shape, return habit, and the browser as a doorway. |
| GamesIndustry.biz, 17 Jul 2026 ([link](https://www.gamesindustry.biz/why-releasing-games-on-the-web-could-be-right-for-your-studio-in-2026)) | Web session ~**22 minutes**; one game gets **6–10 minutes**; users try ~3 games per sitting; players bounce to another tab if forced to wait; particle debris, camera shake and light trails keep web players engaged `[E]` | Design for a 6–10 minute first visit. |
| PocketGamer.biz interview with Poki CEO Stein Janssen, 15 Jul 2026 ([link](https://www.pocketgamer.biz/inside-pokis-vision-for-the-future-of-browser-gaming)) | Web players arrive "curiosity-driven", sample several games and share them by link `[E]` | The link is the distribution. |
| PocketGamer.biz, 21 Jan 2025 ([link](https://www.pocketgamer.biz/almost-all-subway-surfers-installs-are-organic-building-a-brand-with-snackable-gameplay-and-memes/)) | SYBO says almost all *Subway Surfers* installs are organic, built on "snackable" play in short bursts `[E]` | Short-burst mobile action can grow by itself. |
| Game Developer, 15 Apr 2025 ([link](https://www.gamedeveloper.com/business/the-huge-hidden-web-game-market-no-one-talks-about-and-how-to-get-in-)) | *Stickman Hook* has **574M plays**, *Monkey Mart* 300M, *Level Devil* 83M; web games often take 1–3 months to build `[E]` | A small browser game can reach hundreds of millions of plays. |
| PocketGamer.biz, 7 Apr 2025, on AppHarbr's player survey ([link](https://www.pocketgamer.biz/bad-ads-are-killing-the-mobile-gaming-experience-heres-how-we-fix-it/)) | **58%** will quit a mobile game immediately because of disruptive ads; **84%** uninstall after repeated ad exposure `[E]` | Ads before play are a real risk. |

Repo facts used `[G]`: phone-first portrait 390x844, touch targets at least
44 px (`PHOTO_CHALLENGE_SPEC.md`); 2:00 timed skate run and free skate are
shipped; survival Day 1 starts at the west town limit on US-72 with a 600 s
clock, then 660 / 720 / 780 / 840 s days (`web/day_cycle.js`); 10 loot nodes on the
Day 1 route; day phase reaches night at 80% of the clock; raids on nights
4, 7, 10; 10-day campaign ends at the Beacon with two endings (Signal,
Homestead) (`SURVIVAL_DESIGN.md`); bike unlocks day 2, car day 5, pickup day
7, SUV day 8; photo tour stamps 10 spots (`PHOTO_CHALLENGE_SPEC.md`); comic
ink and paint post chain exists (`web/comic_look.js`) with a `telltale` style;
performance targets are under 12 MB map download and first playable frame
under 8 s on 4G (`SURVIVAL_DESIGN.md` §6).

---

## 1. Core audience

**One line:** lapsed PC and console survival and open-world players who now
play in short phone breaks, plus the friends they send a link to.

Who they are `[J]`:

- **Ages ~16–34**, more men than women, but not a boys-only game. They have
  played or watched Rust, The Walking Dead, GTA or Fallout. The web-gamer
  survey puts **46%** of online people aged 13–55 playing browser games
  monthly, and **~60%** of 13–20s `[E]`.
- **They play on a phone browser** because there is no install, no account
  and no wait. **83%** of H5 players use a smartphone `[E]`. The top reasons
  to choose browser games are no download (25%) and no pay or register (23%)
  `[E]`.
- **They give us 6–10 minutes on the first visit** and about 11–20 minutes a
  session if we earn it `[E]`. **37%** of web gamers play several times a day
  and **86%** at least a few times a week `[E]`.
- **They arrive from a link or a search**, not from a store page: **45%** of
  web gamers start with a web search and only **23%** go direct `[E]`. A
  friend's share card is our best ad.
- **They do not read.** They were sold by one sentence, one look and the first
  15 seconds of moving. Poki says the first **10–20 seconds** decide `[E]`.
- **The browser is a doorway, not a dead end:** **62%** of web gamers have
  downloaded or bought a game after first playing it on the web `[E]`.

Who they are **not** (at launch) `[J]`: the hardcore Rust clan that wants
100-hour wipes with 50-player bases; the Telltale fan who wants 10 hours of
dialogue trees; the GTA player who wants a 100-hour sandbox. We borrow the
**feeling** of each game, not its size.

Why our game fits this audience `[J]`:

- The day is **2–4 minutes**. That fits a phone break, not a PC evening.
- The browser is **zero install**. No download, no sign-up.
- The style is **instantly readable** on a small screen: comic ink and paint
  gives strong outlines and faces even at phone size.
- The board is a **fast, funny, skill-based movement verb** that most
  survival games do not have. That is our difference.
- GamesIndustry.biz reports that particle debris, camera shake and light
  trails keep web players engaged `[E]`. Our skate-and-comic effects work
  with that finding. `[J]` It should be proved on a phone.

## 2. Three player types

### Type A — The Scavenger (Rust player)

- **Wants:** risk, a haul, a base, and the fear of losing both.
- **Plays in:** 10–20 minute daily sessions, a few days in a row.
- **Evidence:** Rust sold **over 16 million copies** in ten years `[E]` and
  had **>450M sessions** and **>5.8M unique players** in 2025 `[E]`. PC Gamer
  calls it "one of the cruellest games on Steam, and that's what makes it so
  compelling" `[E]`. But GameSpot scored it 3/10 partly because "progression
  is tedious and can be stripped away at any given time" `[E]`. Risk cuts
  both ways.
- **Pitch to them:** "Two minutes of daylight. Search the town. Get back
  before dark. Build walls before night 4."
- **What keeps them:** a base they built, a gate that held, a better board,
  the next raid preview.

### Type B — The Story Tourist (Telltale player)

- **Wants:** a place, people, and choices that are remembered and compared.
- **Plays in:** one sitting for one "episode", then tells someone.
- **Evidence:** TWD sold **1 million episodes in two weeks** `[E]` and later
  **80 million episodes** for over **$300M** `[E]`. Telltale's GDC panel
  showed **75%** of players saved Carley and **25%** saved Doug `[E]`.
  Telltale's own choice-statistics trailer reported numbers like **87%**
  waited instead of shooting `[E]`. The postmortem says those stats made a
  single-player game social `[E]`. Eurogamer says the game is "about
  negotiating human relationships" `[E]`. Polygon says the choice structure
  made it a favourite of gaming YouTubers `[E]`.
- **Pitch to them:** "The town is the main character. Ten days. Two endings:
  call for rescue, or stay and make Rogersville yours."
- **What keeps them:** the dawn report, survivors with names, factions, the
  Beacon choice, and the "what did you choose?" screen.

### Type C — The Clip Maker (GTA player)

- **Wants:** cool movement, chaos, and a moment worth showing.
- **Plays in:** short bursts; watches and shares clips.
- **Evidence:** GTA V sold **nearly 235 million units** `[E]` and was
  Twitch's **most-watched game of 2024** with over **1.4 billion hours** `[E]`.
  Rockstar bought the FiveM roleplay team, and FiveM peaked near **270,000**
  concurrent players in February 2023 `[E]`. Take-Two says "hundreds of
  thousands" engage with GTA through roleplay, including watching streamers,
  and players could earn GTA Online items by watching Twitch streamers `[E]`.
  Polygon's 2022 re-review calls GTA 5 "an infrastructural flavor in
  gaming… showing up to comfort you wherever you might want to play it" `[E]`.
- **Pitch to them:** "Grind the guardrail, dodge the Hollow, ollie the
  barricade gap, and get out before the swarm."
- **What keeps them:** style combos, close-call escapes, photo mode, a share
  card, and a run seed friends can try.

> **One more, for reach:** **The Break Player** `[J]`. They never heard of
> Rust, TWD or GTA. They tapped a link in a chat. They are the largest group
> and the easiest to lose. The first minute is built for them.

## 3. Why players stay, come back, tell a friend, watch

| Question | Rust | Telltale TWD | GTA V / Online | What we do `[J]` |
|---|---|---|---|---|
| **Stay** | A base you built must be defended. PC Gamer: "betrayal, cruelty and greed" are the draw `[E]`. | Characters and a relationship story. Eurogamer: it is about "human relationships" `[E]`. | A huge, funny sandbox and heists. IGN 10/10 `[E]`. | Visible base, board tiers and a 2–4 minute day. Each day must end with something **gained** (haul, wall, unlock). |
| **Come back tomorrow** | Monthly updates for ten years straight `[E]`. The game keeps changing. | Choice statistics gave players a reason to compare and replay `[E]`. | Regular updates pull players back: the Chop Shop update brought "the highest number of active users in several years" `[E]`. | An unfinished night: "Night 4: 3 raiders, strength 90. Gate 120 HP." Put the next day's preview on the result screen. Add a date-seeded daily run. |
| **Tell a friend** | Shared survival stories: "betrayal, cruelty and greed" `[E]`. | The choice split is the story: 75% Carley vs 25% Doug was covered by Polygon `[E]`; Telltale turned stats into a trailer `[E]`. | Clip-friendly chaos and roleplay. Players earn rewards by watching streamers `[E]`. | Dawn report plus a share card with 3 numbers and 1 choice ("I banked 14 weight on Day 4 and my gate held. Same seed: try it."). Ending split percentages. |
| **Watch streams** | Streamer events took Rust from under 100,000 to over 1 million Twitch viewers in weeks `[E]`; new and old players joined `[E]`. | The choice structure made the game a favourite of gaming YouTubers doing full playthroughs `[E]`. | #1 on Twitch in 2024 with >1.4B hours `[E]`; roleplay and streamer drops are official parts of GTA Online now `[E]`. | A 2-minute day fits a stream segment. Close calls, dusk chases and night raids are watchable. Photo mode gives thumbnails. The link is the ad. |

Plain reading `[J]`: **staying** is about ownership (base, board, day).
**Coming back** is about change and a scheduled threat (updates, wipes, the
next night). **Telling a friend** is about a short, comparable story. **Being
watched** is about a 2-minute day full of "oh no" moments.

## 4. Our first 5 minutes, first hour, first weekend

Every hook below is written as the exact line the player should feel, not a
feature list. Times are targets from our design docs `[G]`.

### First 5 minutes — "Get one thing and get home"

| Time | What happens (current design) | Exact hook |
|---|---|---|
| 0–10 s | Page opens on the title. One main button: **Begin · Day 1**. | **"No download. No sign-in. One tap and you are on the board."** Must be playable in under 10 seconds: Poki says players leave after 10 s `[E]`; *Stickman Hook* gained 22 points of conversion by cutting load from 29.5 s to 3.7 s `[E]`. Our target is under 8 s on 4G and under 12 MB `[G]`. A progress bar and a low-detail first view are better than a blank screen. |
| 10–30 s | Spawn at the west town limit by the town sign, the quarantine barricade gap and the BRIDGE OUT board. | **"The road is closed. The town is quiet."** The skateboard moves on the first touch or key press. No tutorial wall: one line and an arrow. |
| 30–60 s | First loot crate about 60 m in (`SURVIVAL_PACING_AUDIT.md`). Hold Use for 1.2 s. | **"Search it. Take it. Keep moving."** The first pickup toast shows the item and its weight. The clock is visible but calm. |
| 1–3 min | Ride toward the US-72 strip; 10 loot nodes along the way; objectives move sign → strip → Town Hall. Dusk warning at 75% of the day; swarm risk at 80%. | **"That's the sunset warning. Do you push for one more crate?"** The one decision that defines the game happens here. |
| 3–5 min | Day ends at Town Hall or in the dark. Result card: haul weight, stops reached, day number. | **"You banked 13 weight. Here is what it buys."** Show the first wall or campfire price, then one button: **Next day**. |

If the player leaves after 5 minutes, they should remember: *the board, the
sunset warning, and one crate they should not have stopped for.*

### First hour — "The gate held" (Days 1–5)

- **Day 2:** the bike unlocks (`SURVIVAL_DESIGN.md`). Hook: *"The bike is
  yours. Downtown is now reachable before dark."* Speed is map access.
- **Day 3:** Safehouse and the second survivor. Hook: *"Someone else is
  counting on the walls you build."*
- **Day 4:** first night raid: 3 raiders, strength 90. Hook: *"Night 4. Your
  gate has 120 HP. You have until dusk to repair it."* Show the defense
  score before night, so the player can choose to repair or risk it.
- **Dawn report:** damage, stolen goods, repair bill. Hook: *"The gate held at
  45/120. They took 2 water. One nail would have saved it."* This is the
  story moment of the first hour.
- **Persistence:** the save survives a closed tab, a tab switch and a phone
  call. Hook: **Continue · Day 4** on the title. A lost save loses the player.

If the player leaves after one hour, they should remember: *the night my gate
almost broke.*

### First weekend — "Which ending did you get?" (Days 5–10 + extras)

- **Days 5–8:** car, pickup, SUV; downtown, school, north side; raiders
  demand a toll; trader prices rise. Hook: *"The town opens up. Now you have
  something worth raiding."*
- **Day 10:** build the Beacon and choose **Signal** or **Homestead**.
  Hook: *"Call for rescue, or stay and make Rogersville yours."*
- **Choice screen:** after the ending, show the split: *"X% called for rescue.
  Y% stayed."* Telltale's stats trailer and GDC talk showed that players like
  to compare their choice `[E]`. Add a share card.
- **Weekend extras:** Photo Tour (10 survey spots, one cosmetic stamp `[G]`),
  the 2:00 timed skate run for a best score, and a fresh seeded start friends
  can compare. Hook: *"Same town. Same route. Can your friend beat your Day 4
  haul?"*

If the player leaves after the weekend, the goal is that they send the link to
at least one friend.

## 5. Ten retention hooks we can build (browser + phone fit)

Each hook is small, needs no account or server, and works with touch and
`localStorage`. Order is rough value for effort `[J]`.

1. **One-tap Continue with a next-day preview.** Title shows `Continue · Day
   4` and one line on what is coming ("Bike unlocks tomorrow", "Night 4 raid
   tonight"). Saves are versioned (`rsw.save.v1`) with a backup key and
   autosave on day end, pause and tab hide (`SURVIVAL_DESIGN.md` §6). Why:
   returning is one tap, and the reason to return is visible before play.
2. **Two-sentence result card with a "what it buys" line.** After each day:
   haul weight, stops, and the next wall or campfire cost. One primary
   button: `Next day`. Why: every 2–4 minute loop ends on a gain, not a score.
3. **Dawn report as a 10-second story beat.** Show gate HP, what raiders
   took, and a single `Repair` button. Example: "Gate held at 45/120. They
   took 2 water." Why: the base feels alive and the night raid has a
   consequence the player can fix in one tap.
4. **Share card (no login).** A generated summary: day, weight banked, gate
   HP, ending, plus a "same seed" code. Use the phone share sheet (Web Share
   API) with a copy-text fallback. Why: word of mouth needs one artifact.
   Web players already share games by link `[E]`, and TWD's choice stats
   show that a story travels better than a score `[E]`.
5. **Ending split statistic (offline-friendly).** At day 10, show the known
   totals baked at build time ("Signal 58% · Homestead 42%") and the player's
   choice. Update the numbers only on releases. Why: cheap, no backend, and
   gives a reason to talk and replay. Telltale used the same idea `[E]`.
6. **Date-seeded Daily Run.** Day 1 loot order and starting item are chosen
   from today's date, so every player gets the same run and can compare cards.
   A separate Free Run keeps the current fixed route. Why: a scheduled fresh
   start gives a daily reason to return, like Rust's monthly update rhythm
   `[E]` in one tap.
7. **Night-4 and Day-10 counters on the HUD.** A small line such as `Night 4
   raid in 2 days` and the defense score. Why: a countdown turns "one more
   day" into a plan.
8. **Board tier ladder on the pause screen.** Show Stock → Road wheels →
   Reinforced deck → Night rig with the next cost. The board is the
   character (`SURVIVAL_DESIGN.md`). Why: a visible goal that is not the base.
9. **Survey points / Photo Tour stamps.** Stamp each of the 10 photo spots on
   arrival: `Photo spot 7 ✓ 4/10`. A 10/10 cosmetic marker on completion.
   Why: turns the real town into a collectible, and it is already specified
   (`PHOTO_CHALLENGE_SPEC.md`).
10. **One-tap clip / photo share with a "close call" tag.** Use the existing
    photo mode; on phone, save a PNG or share it. Add a tag when the day
    ended near dusk or a Hollow was close: "Escaped the swarm by 4 s."
    Why: gives the Clip Maker a thumbnail and gives the feed a reason to
    click. Watching and playing feed each other in GTA `[E]`.

Phone and browser rules for all ten `[J]`: one thumb, targets at least 44 px,
safe-area insets, readable text on a 390x844 portrait screen, no new on-screen
buttons beyond the two allowed ones (`SURVIVAL_DESIGN.md` §6), audio always
optional, and every failure shown in the HUD, never the console.

## 6. Five things that lose a browser player in the first minute

1. **Slow first load.** Poki says players move on if loading takes more than
   10 s `[E]`. *Stickman Hook* lost 22 points of conversion going from a
   3.7 s HTML5 load (6 MB) to a 29.5 s WebGL load (40 MB) `[E]`. **46%** of
   web gamers have quit a mobile game for slow opening `[E]`. `[J]` Our town
   is heavy. Fix: load a tiny first view, show a real progress bar, and start
   play before the whole town is ready. Our target is under 8 s on 4G; test
   it on a real mid-range phone.
2. **A wall before play.** Sign-in, cookie banners, a story intro, audio
   permission prompts, a mode picker with five buttons, or a title that is
   only a poster. `[J]` No download and no registration are among the top
   reasons people pick browser games `[E]`. The title gets one primary
   button: `Begin · Day 1`. Free skate and the timed run stay as smaller
   buttons.
3. **Not knowing what to do or press.** Unclear touch controls, tiny buttons,
   or too many new buttons at once. Poki says the first 10–20 seconds decide
   `[E]`. `[J]` The first 30 seconds need one objective line, one visible
   arrow, one Use prompt, and controls that respond on the first touch. Keep
   the 5-button pad plus Use and Bag, no more.
4. **Lost at spawn or buried in HUD.** An intro card with paragraphs, a
   minimap with no goal, or a spawn where nothing happens. `[J]` The town
   sign, the barricade gap and the first crate 60 m in are the tutorial. Show
   one goal at a time: pass the sign, reach the strip, reach Town Hall.
5. **Ads, install nags, or a blank screen.** **58%** of mobile players say
   they will quit a game immediately because of disruptive ads, and **84%**
   uninstall after repeated ad exposure `[E]`. `[J]` No ad before play, no
   "download the app" popup, no paywall in day 1. If WebGL or the comic post
   chain fails on a phone, fall back and show a HUD message; never a black
   canvas.

## Uncertain or unverified

- **No playtest data for our game yet.** Every time estimate for our first 5
  minutes is a design target, not a measured session. We have not measured
  phone load time, first-touch success, or Day 1 completion by real players.
- **Our Day 1 is tight.** The pacing audit finds Day 1 is completable only by
  a near-perfect new player and a 120 s day was not viable on the bike (the day
  clock is now 600 s Day 1, then 660 / 720 / 780 / 840 s; `web/day_cycle.js`)
  (`SURVIVAL_PACING_AUDIT.md`). That is a first-session risk: a player who
  runs out of daylight on Day 1 may not come back. Fix pacing before spending
  on retention hooks.
- **Survey numbers are self-reported.** The Poki and Google × Newzoo figures
  come from player surveys, not from game telemetry. Use them for direction,
  not for promises.
- **No official GTA Online monthly player count is published.** Take-Two
  publishes unit sales, sales records and update results, not a monthly
  player figure. I did not use third-party estimates.
- **No named-outlet streaming numbers for Telltale's TWD.** The stream
  evidence for TWD is Polygon's report on YouTuber playthroughs, not
  viewership hours.
- **No gun-specific evidence.** The numbers above are for survival, choice
  and open-world games in general. I found no published data that says guns
  alone improve browser retention. `[J]` Guns help the Clip Maker and the
  Scavenger; the base, the clock and the share card are the broader hooks.
- **The comic look is built but not yet confirmed live** (`docs/COMIC_VFX.md`:
  "nothing here has been rendered" at time of writing). Its audience value
  is a judgment until the first phone screenshot exists.

## Status

- **PASS:** repo docs read; evidence collected from allowed sources only, with
  no Reddit or forum posts; audience, 3 player types, 4 "why" answers, 5 min /
  1 hour / weekend hooks, 10 buildable hooks, 5 first-minute killers written.
  No game code changed.
- **ISSUES:** Day 1/Day 2 pacing risk (above) works against retention; no
  measured phone load time yet.
- **BLOCKED:** nothing for this doc.
