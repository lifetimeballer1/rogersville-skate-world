# F15 evidence hooks — browser rig at 390×844

Branch `f15-pacing` (off F14 `9fcfd5ef`). Everything below is already wired in the
working tree. Real taps for choices; hooks only set save/day pre-state or read.

## Probe setup (same as F12–F14)

- `mkdir _f15_probe`; symlink every root entry EXCEPT `index.html`; **COPY** root
  `index.html` to `_f15_probe/index.html` as a real file and patch the copy:
  `@media (pointer:fine){` → `@media (pointer:fine) and (min-width:99999px){`,
  and insert in `<head>`:
  `<script>(function(){var mm=window.matchMedia.bind(window);window.matchMedia=function(q){if(/pointer:\s*coarse/.test(q))return {matches:true,media:q,addEventListener:function(){},removeEventListener:function(){},addListener:function(){},removeListener:function(){}};return mm(q);};})();</script>`
- Real `_f15_probe/wrap.html`: `<iframe src="index.html" style="width:390px;height:844px;border:0;display:block">`.
- `python3 -m http.server 3019` from the workspace root (background).
- Open `https://pv-9d4fb51623a7-agent37-579dc133-6b6e-47b4-9a93-3b99ab7e5257.freebuff.site/_f15_probe/wrap.html`,
  frame = `frames().find(/ _f15_probe\/index\.html/)`, shots via CDP
  `Page.captureScreenshot` clip 390×844, ONLY after the load screen is gone
  (`__rswLoadScreen.dismiss()`, wait for `ready gone`).
- Fresh profile: goto root `index.html` on that host, `localStorage.clear()`, goto
  wrap, wait `window.__rsw` + body `rsw-touch`, load screen gone, click
  `#survive-btn`, `__rsw.survival.hud.closeCards()`.
- Cloud browser ~2 fps; keep each `preview_playwright` call under 110 s; poll in
  one `frame.evaluate`.

## Hooks (real names)

| Hook | Returns / does |
|---|---|
| `__rsw.f15()` | `{ day, state:{found,weapons}, unlock:<today's UNLOCK_TABLE row>, unlocksUpTo, tenDays:[10 rows {day,open,today,piece,weapon,sideJob,night,line}], discoveries:[{id,name,x,y,found}], weaponSpawns:[{id,day,weapon,x,y,taken}], routeCache:{id,x:88,y:-657,risk:2,label:'The Leaning Oak cache'}, landmark:{id:'oak',name:'The Leaning Oak',x:84,y:-661} }` |
| `__rsw.f15Use()` | the F15 Use action at the player's spot (`{kind:'story-f15', label}`, the prompt text) or `null` |
| `__rsw.waking()` | the waking card now: `{title, report:[], waking:[3 lines], lines:[3], darkInMin}` |
| `__rsw.journalModel()` | journal model incl. `tenDays`, `found`, `landmark` |
| `__rsw.openJournal()` | opens the journal sheet (renders `FOUND ALONG THE WAY` + `TEN DAYS — ONE NEW THING A DAY`) |
| `__rsw.pressUse()` | the real Use tap (same as the Use button) |
| `__rsw.setPlayerPos(x,y)` | move the player (walking stand-in; use the road/board coords below) |
| `__rsw.setSurvivalDay(day)` / `__rsw.setDayProgress(p)` | save-state setters for the day and the day clock (in-memory; a reload resets them) |
| `__rsw.survival.hud.closeCards()` / `closeRadioCall()` | close cards before shots |
| `__rsw.inventory` | live inventory object (read before/after a reward) |
| `__rsw.layoutAudit()` / `__rsw.cardOpen()` | F13 modal + overlap audit (must stay `ok:true`) |

Coords (scene metres): spawn `START_1295` (26,-630); 1205 lot `HOME_SITE`
(154,-683); route cache **f15-route-cache** (88,-657) label *The Leaning Oak
cache* (risk 2, noise 15); landmark **The Leaning Oak** `oak` (84,-661);
discoveries: `note` (56,-653) *The Folded Note*; `cache` (108,-672) *The
Turnaround Cache*; `yard` (196,-660) *The Quiet Yard*; `view` (2150,-2640)
*The Strip Overlook*; weapon sites: `spawn1295` (26,-630), `house1205`
(150,-688), `barn1205` (163,-692), `yard1205` (170,-690), `strip` (2140,-2660),
`stripW` (2110,-2655).

## Evidence script

### A. Ten-day scripted run (a shot per day + unlock table vs live state)

For day 1..10: `__rsw.survival.hud.closeCards()`, `__rsw.setSurvivalDay(day)`,
wait one tick; read `const s = __rsw.f15()`; compare `s.unlock` (piece / weapon /
sideJob / night) and `s.tenDays.filter(r=>r.open).length === day` with the
table in `docs/design/F15_UNLOCK_TABLE.md`; record the row. Shot per day of
that day's new thing (real view where cheap):
- day 1 — the route cache + The Leaning Oak on the spawn→1205 walk
  (`f15_day01_route_cache.png`), the risk-2 prompt/label read from the
  scavenge prompt at (88,-657) (`f15_day01_cache_prompt.png`); the landmark
  prop at (84,-661) (`f15_day01_landmark.png`).
- day 2 — weapon spawn `w-d2` crowbar at barn1205 (163,-692): stand there,
  `pressUse()` → card `TAKE THE CROWBAR` (`f15_day02_weapon_card.png`) → tap
  `Take the crowbar` → toast + `f15().weaponSpawns` w-d2 `taken:true`.
- day 3 — recipe bandage; day 4 workbench; day 5 field_repair + scrap run;
  day 6 harden; day 7 water_collector + bat spawn at strip; day 8
  temper_barrier + courier + crowbar at stripW; day 9 brace_repair + hatchet at
  strip; day 10 beacon + bat at barn1205: for each, open the journal and shoot
  the TEN DAYS section with that day marked `TODAY` (`f15_day<NN>_journal.png`)
  and, where a world shot is cheap, the weapon spawn card/Use prompt on that
  day's site.
- One clean journal shot of the whole TEN DAYS section at day 5
  (`f15_journal_ten_days.png`), scroll the journal body to `rsw-journal-ten-days`.

### B. Waking summary (three lines on the dawn card)

- Fast path: at dawn of a day, read `__rsw.waking()` → record the 3 lines
  (`Last night: …`, `Today: …`, `Dark in N min.`).
- Live dawn: from day N at play, `__rsw.setDayProgress(0.998)` and step frames
  (or wait) to cross dawn; the `DAY N+1 · DAWN REPORT` intro card
  (`#rsw-survival-hud .sh-intro.sh-on`) then shows the report lines and the
  three waking lines underneath; take the shot the moment `.sh-intro.sh-on`
  has the `Dark in` line (`f15_waking_dawn_card.png`) and record the lines.
  The intro card lasts 8 s.
- Also record that the mission plate (`#sh-goal`) still shows the mission ask
  (the waking lines never replace it).

### C. Discoveries (one card + state dump each)

For each of `note`, `cache`, `yard`, `view`: `setPlayerPos(x,y)`; wait a tick;
`pressUse()` → `#npc-dialogue.open.late-card` with the title (`THE FOLDED NOTE`
etc.), the line, the `Take it — +N …` button and `Leave it`; shot
(`f15_disc_<id>_card.png`); tap `Take it` (real tap); record
`inventory` before/after, the toast (`+1 chit, taped to the paper.` etc.),
`__rsw.f15().state.found`, and open the journal → `FOUND ALONG THE WAY` entry
(`f15_disc_<id>_journal.png`). Second `pressUse()` at the same spot must give
no F15 prompt (`f15Use()` null).

### D. Route cache + landmark (boss's call from F12)

- Stand at the cache (88,-657): the scavenge prompt names *The Leaning Oak
  cache* and the search ring is the loud tier (risk 2, amber) — shot
  `f15_route_cache_prompt.png`; `__rsw.f15().routeCache` dump.
- Stand near the oak (84,-661) facing the cache: shot
  `f15_landmark_leaning_oak.png`; record `__rsw.f15().landmark`.
- Hit the journal → TEN DAYS footer shows `Landmark on the walk: The Leaning
  Oak, between 1295 and 1205 on Turner Lindsey.`

### E. Journal TEN DAYS + layout

- `__rsw.openJournal()` → shot `f15_journal_ten_days.png`; body scrolls (the
  journal body is the scroll region, F13 rules); close button 44 px+.
- With a discovery card open: `__rsw.layoutAudit()` must be `ok:true`,
  `overlaps: []`, `cardOpen:true` (F13 modal rule still holds for the F15 card).

### F. Difficulty numbers (from the node sim, not the browser)

`node tests/js/f15_pacing_test.mjs` runs `tierVerdicts()` (the scripted
day-step sim on the real night raid) and the numbers are written in
`docs/design/F15_PACING_RESULTS.md`: nights 1–3 fresh yard + blade, 0 HP lost;
4–7 fence ring + plan, 0/0/9/9 HP lost; 8–10 prepared yard, 45/45/90 HP lost;
ammo spent 0 every night; all survived and held. A browser run cannot reproduce
the raid sim frame by frame in the cloud rig; the sim output file is the
evidence for the curve.

## Notes / known

- `setSurvivalDay` is in-memory: after a reload the day is the saved day (the
  probe's earlier F11 note: the HUD read DAY 1 after reload).
- The F15 card is the standard `#npc-dialogue.open.late-card` (F13 rules: body
  scroll region, buttons 50 px, card-open hides the rail/strip/help).
- Real taps only for the choices: `Take it`/`Take the <weapon>` are real taps;
  `setPlayerPos` is the walking stand-in (same as F12–F14 evidence runs).
