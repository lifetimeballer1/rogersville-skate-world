# Playtest record — F1 first ten minutes

- Date: 2026-12-22
- Tester: Buffy (Freebuff cloud browser)
- Branch / PR: `f1-first-ten-minutes` → PR into `feat/rogersville-skate-world` (see PR body)
- Local HEAD SHA: see the PR head SHA in the final report
- Live Pages URL + SHA (from `docs/evidence/fun_audit/live_pages.json`): not re-deployed for F1; still `802f59b7` (F0 record)
- Device / viewport: 390×844 wrapper `docs/evidence/fun_audit/phone_wrapper.html` in the cloud browser, wrapper page zoomed to 0.85/0.77 so the whole 844 px frame fits the 659–660 px browser window (iframe layout stays 390×844 CSS px)
- Pointer: mouse (fine pointer; touch HUD does not mount)
- Start state: fresh profile (`localStorage` cleared; only `rsw.guide.v1` and `rsw.survival.v2` after Begin)
- Mode: `[RUN]` natural play: real DOM taps, real key events (W/A/D/S/E) dispatched to the iframe window, no teleport, no `setStory`, no `debugForceStep`, no `setSurvivalDay`. A steering script picked the keys because the cloud browser runs at ~1–2 fps; it only read `player`, `guide.progress()`, `guide.targetInfo()` and dispatched keys.

State dump: `playtest_state.json` (timers, targets, boxes, hit tests).

## Pass conditions (F1 goal)

> A new player on a phone reads Ruth's letter, rides 140 m, claims 1205 and builds one thing inside the first 10 minutes, guided by one plate that tells the truth.

| Condition | Expected | Observed | Pass? |
|---|---|---|---|
| Arrival and letter first | arrival card → Ruth's letter, clock paused while reading | arrival card at 0:00, letter 0:49–2:45, clock 06:00 at wall 1:10 while both cards were open (paused) | yes |
| One plate | while a story stage is active the story owns the plate; guide is a hint chip with no distance | story `help1`: objective "Broken “help” — outskirts. Ride out or wait — 527 m" at [8,50,216,102]; guide panel class `guide-chip`, text "Hint: Stay alive until dawn", step meta and arrow `display:none`, box [190,316,380,355], 0 overlaps with every HUD box | yes |
| Home target | guide home step targets 1205, never Lee St | step 3 "Ride to the white house at 1205", target `turner-1205-white-house` (153,-683), route 167.0 m; Lee St never shown | yes |
| Ride and claim | stand on the 1205 lot, claim it | arrived 8:35–8:44, tapped the gold lot pill at 9:20 → base site `turner-1205-white-house`, guide step 4 | yes |
| Build one thing | barricade the front door | build panel opened with the claim; tapped `Barricade` at 10:30 → house front door barricaded, guide step 5 "Survive until morning" | yes |
| Radio "help" after barricade | broken call fires when the door is barricaded | tapped `Done` at 11:21 → next tick `story.early = help1`, radio call card "BAG RADIO · STATIC …help…", objective above | yes (11:25 wall clock, see limit below) |
| Letter fits 844 with longest letter | body scrolls inside the panel, action pinned and visible | letter + call block: panel 12..832 in a 843 viewport, body scrolls 735/688, `Back to the road` at 762..814 visible; at iframe height 600: body 735/445, close still visible -> scrolls, action stays pinned | yes |
| Arrival card height | actions visible without scrolling the card | panel 239..605, Read 476..528, Ride on 536..588, both pinned and visible | yes |
| Toast not clipped | longest pickup toast fits and wraps | "Found 1 food, 1 water, 1 lockpick · Common": box [8,196,305,250], scrollW 297 = clientW 297, 2 lines, full text visible in `s05_t0450.png` | yes |
| Side buttons and pill off cards and health bars | no button or pill over an open card or the needs bars | while a card is open HUD z = 70 (`sh-card-on`); `elementFromPoint` at Build/Map/Kit/health/needs centres returns `#sh-arrival`; pill box [108,540,283,592] vs needs [8,605,216,716] -> 13 px gap | yes |

## Steps

| # | Action (exact tap / key) | Expected | Observed | State read-back | Screenshot |
|---|---|---|---|---|---|
| 1 | Title → `Begin · Survival` | fresh run, arrival card, clock held | arrival card at 0:00, clock 06:00 at 0:38 | guide step 0 target (28.06,-632.18) | `s00_arrival.png`, `s00_arrival_844.png` |
| 2 | `Read Ruth's letter` (0:49) | full letter card, clock held | letter panel 123..720, close 651..703 visible, clock 06:00 at 1:10 | story letterRead true, arrivalSeen true | `s01_letter.png` |
| 3 | `Back to the road` (2:45), walk to the board with W/A/D | step 0 auto-completes, ride skate | step 1 at 3:11 | loot node #4 at (15.3,-639), 14.2 m | `s03_t0300.png` |
| 4 | Ride to the cache, press E | search completes, "Found …" toast | step 2 at 4:45, toast two lines inside the paper | target 1205 (153,-683), route 167.0 m | `s04_t0400.png`, `s05_t0450.png` |
| 5 | Hold W and steer along Turner Lindsey | arrive on the 1205 lot | step 3 at 8:44, pill "Move base here" at [108,540,283,592] | player (146.5,-681.3) | `s06_t0620.png`, `s07_t0835.png` |
| 6 | Tap the gold lot pill (9:20) | claim 1205, build panel opens | guide step 4 "Barricade the front door", base site 1205 | claim opened `bb-house-barricade` | `s08_t1010_buildpanel.png` |
| 7 | Tap `Barricade` (10:30), tap `Done` (11:21) | front door barricaded, radio call, story owns plate | step 5 "Survive until morning"; story `help1` at 11:25; guide → `guide-chip` | objective "Broken “help” — outskirts. Ride out or wait"; radio card `sh-on` | `s09_help_chip.png` |
| 8 | Reload on the fixed build, `Begin · Survival` to resume | same state, fixed chip placement | story plate + hint chip, 0 overlaps | storage `rsw.guide.v1` v3 step 5 armedDay 1 homeSiteId 1205 | `s09_help_chip.png` |
| 9 | Radio sheet with the call block (longest letter) | scrolls inside the panel, action pinned | panel 12..832, body 735/688, close 762..814 visible | see `playtest_state.json` | `s10_letter_long_call.png` |

## What this record does NOT cover

- **Wall-clock timing is inflated by the cloud browser.** SwiftShader ran the sim at ~0.1× real time (rider held v = 10 m/s sim, moved 0.5–0.65 m/s wall clock) and each preview tool call added 5–15 s. So the 9:00 mark falls while riding 11 m from 1205; the claim landed at 9:20, the barricade at 10:30, the radio call at 11:25 wall clock. Sim time for the same steps is about 25 s of riding plus the two card reads. The "inside 10 minutes" claim on a real phone rests on that sim time, not on this wall clock.
- **Steering was scripted.** Real key events, but chosen by a script reading player/guide state. No state hooks were used.
- **No touch HUD.** The wrapper is a fine-pointer page; the touch stick, Go/Ollie/Use orbs and the real phone safe areas were not exercised. `sh-needs` geometry here is the pointer-fine layout (bottom 128), not the touch layout (bottom 8).
- **No real iPhone.** Frame rate, heat, Safari, touch targets and the touch layout need a real iPhone check: fresh Safari profile → same 9 taps, confirm the hint chip sits right of centre under the rail with no overlap, the needs bars at bottom 8 px are clear of the pill (pill bottom 252), and the letter scrolls with the button pinned.
- **Check `late-use-no-choice`** (plan finding #3, mid/late arcs) is still live and stays in the known-failures baseline; it is not part of F1.

## Verdict

- Pass conditions met: 10 of 10 (with the wall-clock and touch limits above).
- Open issues found: none new in F1. Note for Jesce: on a fresh profile the 1205 pill reads "Move base here — Archives your current lot" (not "Claim this lot") because the profile still carries the legacy `lee-st-house` base (B2). The guide hint text now says "Tap the gold lot button" so both cases are truthful; if Jesce prefers a literal "Claim this lot" on a fresh profile, the change is to stop treating the legacy default base as a claimed lot in `web/base_build.js` `inferClaim`.
- Next step: F2 from `docs/design/GAME_FUN_PLAN.md`, after boss review of F1.
