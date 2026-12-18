# Audience hooks — who plays *Rogersville: After the Quiet*, and why

Status: **design research, no game code.** Written 2026-12-18 for the owner.
Question: what captures the audience for a phone-first, browser survival game
with skateboards, guns, a base, loot, the Hollow and raiders, drawn in a
Telltale comic ink-and-paint style?

**Labels.** `[E]` means evidence with a source (number, date, link). Most
numbers are public statements or third-party trackers; trackers marked
"unaudited" are direction, not fact. `[J]` means my judgment, not a measured
result. `[G]` means a fact about our repo.

## Goal

Find the people who would play this game in a phone browser, and name the
hooks that make them stay for day 1, day 2 and day 10.

## Plan

1. Read our design docs (README, survival design, shell design, photo
   challenge, balance, pacing, VFX).
2. Collect real numbers for Rust, Telltale's *The Walking Dead*, GTA V /
   GTA Online, and browser-game discovery and load time.
3. Turn that into: core audience, 3 player types, the 4 "why" questions, the
   first 5 minutes / hour / weekend, 10 hooks we can build, and 5 first-minute
   killers.

## Evidence base

| Source | Number | Use |
|---|---|---|
| Facepunch year-in-review, 1 Jan 2026 ([link](https://rust.facepunch.com/news/surviving-12-years)) | Rust 2025: peak **259,646** concurrent, **>5.8M** unique players, **>450M** sessions, **>700M** hours `[E]` | Survival has a huge long-tail audience. |
| Sensor Tower / VGI ([link](https://app.sensortower.com/vgi/game/rust)) | Rust median playtime **59 h**, average 456 h per owner `[E]` | Rust players stay for months, not one session. |
| rustlite.com, 17 Nov 2026 (community dataset, unaudited) | Active Rust players: median **~36 min/day** `[E, unaudited]` | Even deep survival players play in short daily blocks. |
| Spawnboost / whenisforcewiperust (fan trackers, unaudited) | Rust force-wipe Thursday peaks **~28% above** a normal day `[E, unaudited]` | A scheduled fresh start pulls lapsed players back. |
| PC Gamer, Jan 2021 ([link](https://www.pcgamer.com/rust-tops-a-million-peak-viewers-on-twitch-thanks-to-dozens-of-big-time-streamers/)) | Streamer Rust server pushed Rust past **1M Twitch viewers** on 3 Jan 2021 `[E]` | Streamers create the big spikes. |
| Telltale / PR Newswire, 17 May 2012 ([link](https://www.prnewswire.com/news-releases/one-million-episodes-of-telltale-games-the-walking-dead-sold-in-first-two-weeks-151855765.html)) | **1M episodes** sold in 2 weeks `[E]` | Choice-driven story sells on word of mouth. |
| Polygon, 6 Jan 2013 ([link](https://www.polygon.com/2013/1/6/3844458/the-walking-dead-has-sold-more-than-8-5-million-episodes)) | **8.5M episodes** by Jan 2013 `[E]` | |
| Telltale postmortem, Game Developer 2012 ([link](https://www.gamedeveloper.com/design/classic-postmortem-telltale-games-the-walking-dead-2012)) | End-of-episode **choice statistics** ("your choice vs all players") made a single-player game social `[E]` | Choice stats are a share tool. |
| Let's Play Index (unaudited) | TWD Season 1: **6.17B YouTube views**, 475k videos `[E, unaudited]` | Story games are watchable. |
| PS trophy data, fan-compiled | Only **~47.6%** finish TWD Season 1 on PS4 `[E, unaudited]` | Many start; fewer finish. Short arcs beat long ones. |
| Take-Two via RockstarSpy, Nov 2026 ([link](https://rockstarspy.com/gta-5/gta-5-sales/)) | GTA V **~235M** units sold-in `[E]` | |
| Ampere via Rolling Stone, Nov 2024 ([link](https://www.rollingstone.com/culture/rs-gaming/gta-online-roleplay-has-kept-game-alive-until-gta-vi-1235326435)) | GTA V **~20M players/month** `[E]` | |
| The Verge, Dec 2024 ([link](https://www.theverge.com/news/655394/gta-5-most-watched-twitch-game-gta-vi)) | GTA V was **#1 on Twitch in 2024**, >1.4B hours watched `[E]` | |
| Hatchet, 2026 (unaudited) | GTA V roleplay: **220M hours watched** Jan–Sep 2026, 82% of all RP viewing `[E, unaudited]` | Players watch other players' stories. |
| Google/YouTube, 2026 ([PDF](https://services.google.com/fh/files/misc/tr26_gta_rp.pdf)) | GTA RP **>8B all-time views** `[E]` | |
| Poki, 2026 ([report](https://poki.com/blog/state-of-web-gaming-report-2026)) | **100M monthly players** (2025); **625M players, 11.1B gameplays** in 2025 `[E]` | The browser audience is huge. |
| Google/Newzoo H5 study via GameDevReports, 28 Sep 2026 ([link](https://gamedevreports.substack.com/p/google-and-newzoo-the-h5-gaming-audience)) | **45%** of web gamers start at a search engine, **23%** go direct. Top quit reasons: **ads 39%, slow load 37%, pay-to-win 30%** `[E]` | Discovery is search; slow load kills. |
| Poki blog, 16 May 2026 ([link](https://poki.com/blog/what-makes-high-quality-browser-game)) | *Stickman Hook*: WebGL 40 MB / 29.5 s load = **50%** click-to-play; HTML5 6 MB / 3.7 s = **72%** (+22 points) `[E]` | Load time is conversion. |
| Poki guidance via browsergaming.com, 15 Nov 2026 ([link](https://browsergaming.com/guides/publish-a-browser-game/)) | Players move on if loading takes **more than 10 s** `[E]` | Our hard budget. |
| Poki 2026 report | **46%** of web gamers quit a mobile game for slow open; **28%** for large download `[E]` | |
| GamesIndustry.biz, 17 Jul 2026 ([link](https://www.gamesindustry.biz/why-releasing-games-on-the-web-could-be-right-for-your-studio-in-2026)) | Web session ~**22 min**; one game gets **6–10 min**; users try ~3 games per sitting `[E]` | Design for a 6–10 minute first visit. |
| Crag.gg summary of 2026 browser data (unaudited) | **86%** play a few times a week, **37%** several times a day `[E, unaudited]` | Daily return is normal on the web. |
| Poki 2026 report (self-reported survey) | **62%** of web gamers downloaded or bought a game after first playing it in a browser `[E]` | The browser is a doorway to fans. |

Repo facts used `[G]`: phone-first portrait 390x844, touch targets at least
44 px (`PHOTO_CHALLENGE_SPEC.md`); 2:00 timed skate run and free skate are
shipped; survival Day 1 starts at the west town limit on US-72 with a 240 s
clock, then 120 s days (`SURVIVAL_PACING_AUDIT.md`); 10 loot nodes on the
Day 1 route; day phase reaches night at 80% of the clock; raids on nights
4, 7, 10; 10-day campaign ends at the Beacon with two endings (Signal,
Homestead) (`SURVIVAL_DESIGN.md`); bike unlocks day 2, car day 5, pickup day
7, SUV day 8; photo tour stamps 10 spots (`PHOTO_CHALLENGE_SPEC.md`); comic
ink and paint post chain exists (`web/comic_look.js`) with a `telltale` style;
performance targets are under 12 MB map download and first playable frame
under 8 s on 4G (`SURVIVAL_DESIGN.md` §6).

---

## 1. Core audience

**One line:** lapsed PC/console survival and open-world players who now play
in short phone breaks, plus the friends they send a link to.

Who they are `[J]`:

- **Ages ~16–34**, more men than women, but not a boys-only game. They have
  played or watched Rust, The Walking Dead, GTA or Fallout.
- **They play on a phone browser** because there is no install, no account
  and no wait. They can be on a bus, in bed, at lunch, or in class.
- **They give us 6–10 minutes on the first visit** and about 30 minutes a day
  if we earn it (web session data above; Rust active players' median ~36
  min/day).
- **They arrive from a link or a search**, not from a store page: 45% of web
  gamers start at a search engine. A friend's share card is our best ad.
- **They do not read.** They were sold by one sentence, one look and the first
  15 seconds of moving.

Who they are **not** (at launch) `[J]`: the hardcore Rust clan who wants
100-hour wipes with 50-player bases; the Telltale fan who wants 10 hours of
dialogue trees; the GTA player who wants a 100-hour sandbox. We borrow the
**feeling** of each game, not its size.

Why our game fits this audience `[J]`:

- The day is **2–4 minutes**. That is a phone break, not a PC evening.
- The browser is **zero install**. 62% of web gamers later buy or download a
  game they first played in a browser. A good web game still builds fans.
- The style is **instantly readable** on a small screen: comic ink and paint
  gives strong silhouettes and faces even at phone size.
- The board is a **fast, funny, skill-based movement verb** that most
  survival games do not have. That is our difference.

## 2. Three player types

### Type A — The Scavenger (Rust player)

- **Wants:** risk, a haul, a base, and the fear of losing both.
- **Plays in:** 10–20 minute daily sessions, a few days in a row.
- **Evidence:** Rust has >5.8M unique players in 2025 and >450M sessions
  `[E]`. Median playtime is 59 h, so the loop repeats for a long time `[E]`.
  Active players still average only ~36 min/day `[E, unaudited]`.
- **Pitch to them:** "Two minutes of daylight. Search the town. Get back
  before dark. Build walls before night 4."
- **What keeps them:** a base they built, a gate that held, a better board,
  the next raid preview.

### Type B — The Story Tourist (Telltale player)

- **Wants:** a place, people, and choices that are remembered and compared.
- **Plays in:** one sitting for one "episode", then tells someone.
- **Evidence:** TWD sold 1M episodes in 2 weeks `[E]`; the end-of-episode
  choice statistics turned a single-player game into a social topic (Telltale
  postmortem) `[E]`; "Clementine will remember that" became a meme `[E]`.
  But only ~48% finished Season 1 on PS4 `[E, unaudited]`, so the story must
  pay off quickly.
- **Pitch to them:** "The town is the main character. Ten days. Two endings:
  call for rescue, or stay and make Rogersville yours."
- **What keeps them:** the dawn report, survivors with names, factions, the
  Beacon choice, the "what did you choose?" screen.

### Type C — The Clip Maker (GTA player)

- **Wants:** cool movement, chaos, and a moment worth showing.
- **Plays in:** short bursts; watches and shares clips.
- **Evidence:** GTA V is the #1 Twitch game of 2024 (>1.4B hours) `[E]`;
  roleplay is 82% of GTA RP watch time `[E, unaudited]`; GTA RP has >8B
  YouTube views `[E]`. Players watch other players' stories and stunts.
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
| **Stay** | A base you built and a wipe date. Sunk cost is visible. | Characters and a cliffhanger per episode. | Freedom and a personal sandbox story. | Visible base + board tiers + a day clock that ends in 2–4 min. Each day must end with something **gained** (haul, wall, unlock). |
| **Come back tomorrow** | Scheduled force wipe (peaks ~28% above normal on wipe Thursday `[E, unaudited]`). Monthly update promise. | "Next episode" release dates. | Updates, daily goals, RP sessions with a regular crew. | An unfinished night: "Night 4: 3 raiders, strength 90. Gate 120 HP." The next day preview is on the result screen. Daily/date-seeded challenge run. |
| **Tell a friend** | "We got raided at 3 AM." Group stories. | Choice statistics and "Clementine will remember that." | RP clips and "look what happened." | Dawn report + share card with 3 numbers and 1 choice ("I banked 14 weight on Day 4 and my gate held. Same seed: try it."). Ending split percentages. |
| **Watch streams** | Streamer servers hit 1M viewers (Jan 2021 `[E]`); wipe weeks spike. | 6.17B YouTube views on Let's Plays `[E, unaudited]`; viewers argue about choices. | RP is the engine: 220M hours in 2026 `[E, unaudited]`. | A 2-minute day fits a stream segment. Close calls, dusk chases and night raids are watchable. Photo mode gives thumbnails. The link is the ad. |

Plain reading `[J]`: **staying** is about ownership (base, board, day). **Coming
back** is about a scheduled threat and a visible next reward. **Telling a
friend** is about a short, comparable story. **Being watched** is about a
2-minute day full of "oh no" moments.

## 4. Our first 5 minutes, first hour, first weekend

Every hook below is written as the exact line the player should feel, not a
feature list. Times are targets from our design docs `[G]`.

### First 5 minutes — "Get one thing and get home"

| Time | What happens (current design) | Exact hook |
|---|---|---|
| 0–10 s | Page opens on the title. One main button: **Begin · Day 1**. | **"No download. No sign-in. One tap and you are on the board."** Must be playable in under 10 s (target: under 8 s on 4G, under 12 MB map `[G]`). A progress bar and a low-detail first view are better than a blank screen. |
| 10–30 s | Spawn at the west town limit by the town sign, the quarantine barricade gap and the BRIDGE OUT board. | **"The road is closed. The town is quiet."** The skateboard moves on first touch or key press. No tutorial wall: one line and an arrow. |
| 30–60 s | First loot crate about 60 m in (`SURVIVAL_PACING_AUDIT.md`). Hold Use for 1.2 s. | **"Search it. Take it. Keep moving."** First pickup toast shows the item and its weight. The clock is visible but calm. |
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
  Y% stayed."* (Telltale's choice-stat lesson `[E]`.) Add a share card.
- **Weekend extras:** Photo Tour (10 survey spots, one cosmetic stamp
  `[G]`), the 2:00 timed skate run for a best score, and a fresh seeded
  start friends can compare. Hook: *"Same town. Same route. Can your friend
  beat your Day 4 haul?"*

If the player leaves after the weekend, the goal is that they send the link to
at least one friend.

## 5. Ten retention hooks we can build (browser + phone fit)

Each hook is small, needs no account or server, and works with touch and
`localStorage`. Order is rough value for effort.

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
   API) with copy-text fallback. Why: word of mouth needs one artifact. TWD's
   choice stats and GTA clips both show a story travels better than a score.
5. **Ending split statistic (offline-friendly).** At day 10, show the known
   totals baked at build time ("Signal 58% · Homestead 42%") and the player's
   choice. Update the numbers only on releases. Why: cheap, no backend, and
   gives a reason to talk and replay.
6. **Date-seeded Daily Run.** Day 1 loot order and starting item are chosen
   from today's date, so every player gets the same run and can compare cards.
   A separate Free Run keeps the current fixed route. Why: a scheduled fresh
   start is Rust's wipe effect in one tap, and it gives a daily reason to
   return.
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
    click.

Phone and browser rules for all ten `[J]`: one thumb, targets at least 44 px,
safe-area insets, readable text on a 390x844 portrait screen, no new on-screen
buttons beyond the two allowed ones (`SURVIVAL_DESIGN.md` §6), audio always
optional, and every failure shown in the HUD, never the console.

## 6. Five things that lose a browser player in the first minute

1. **Slow first load.** Players leave after 10 s `[E]`. *Stickman Hook* lost
   22 points of conversion going from a 3.7 s HTML5 load to a 29.5 s WebGL
   load `[E]`. `[J]` Our town is heavy. Fix: load a tiny first view, show a
   real progress bar, and start play before the whole town is ready. Our
   target is under 8 s on 4G; test it on a real mid-range phone.
2. **A wall before play.** Sign-in, cookie banners, a story intro, audio
   permission prompts, a mode picker with five buttons, or a title that is
   only a poster. `[J]` The title gets one primary button: `Begin · Day 1`.
   Free skate and the timed run stay as smaller buttons.
3. **Not knowing what to do or press.** Unclear touch controls, tiny buttons,
   or too many new buttons at once. `[J]` The first 30 seconds need one
   objective line, one visible arrow, one Use prompt, and controls that
   respond on the first touch. Keep the 5-button pad plus Use and Bag, no
   more.
4. **Lost at spawn or buried in HUD.** An intro card with paragraphs, a
   minimap with no goal, or a spawn where nothing happens. `[J]` The town
   sign, the barricade gap and the first crate 60 m in are the tutorial. Show
   one goal at a time: pass the sign, reach the strip, reach Town Hall.
5. **Ads, install nags, or a blank screen.** The top quit reasons for web
   games are ads interrupting play (39%), slow loading (37%) and pay-to-win
   (30%) `[E]`. `[J]` No ad before play, no "download the app" popup, no
   paywall in day 1. If WebGL or the comic post chain fails on a phone, fall
   back and show a HUD message; never a black canvas.

## Uncertain or unverified

- **No playtest data for our game yet.** Every time estimate for our first 5
  minutes is a design target, not a measured session. We have not measured
  phone load time, first-touch success, or Day 1 completion by real players.
- **Our Day 1 is tight.** The pacing audit finds Day 1 is completable only by
  a near-perfect new player and Day 2+ at 120 s is not viable on the bike
  (`SURVIVAL_PACING_AUDIT.md`). That is a first-session risk: a player who
  runs out of daylight on Day 1 may not come back. Fix pacing before spending
  on retention hooks.
- **Portal and tracker numbers are unaudited.** Poki/CrazyGames audience
  figures differ by definition; Rust wipe-day percentages and active-day
  averages come from fan trackers. Use them for direction, not for promises.
- **No gun-specific evidence.** The numbers above are for survival, choice
  and open-world games in general. I found no public data that says guns
  alone improve browser retention. `[J]` Guns help the Clip Maker and the
  Scavenger; the base, the clock and the share card are the broader hooks.
- **Rust median *session* length is not published.** The ~36 min/day figure
  is an active-day average from a community dataset, not a session log.
- **The comic look is built but not yet confirmed live** (`docs/COMIC_VFX.md`:
  "nothing here has been rendered" at time of writing). Its audience value
  is a judgment until the first phone screenshot exists.

## Status

- **PASS:** repo docs read; evidence collected with sources; audience, 3
  player types, 4 "why" answers, 5 min / 1 hour / weekend hooks, 10 buildable
  hooks, 5 first-minute killers written. No game code changed.
- **ISSUES:** Day 1/Day 2 pacing risk (above) works against retention; no
  measured phone load time yet.
- **BLOCKED:** nothing for this doc.
