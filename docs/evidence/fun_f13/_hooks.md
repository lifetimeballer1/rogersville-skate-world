# F13 phone UI — probe hooks and evidence script

Branch `f13-phone-ui` (off `cc0f8317`, the F12 head). Everything below runs in
the phone rig at **390×844** and **360×780**, coarse pointer, fresh profile,
real taps. Hooks only set pre-state or read state.

## New hooks (F13, `web/f13_phone_ui.js` + `web/game.js`)

| hook | returns / does |
|---|---|
| `__rsw.layoutAudit()` | `{ w, h, cardOpen, checked, overlaps: [{a,b,w,h,area}], occluded: [id], ok }` (fix pass: a target whose centre hit-tests to a higher layer / a non-target sheet surface is listed in `occluded` and not audited; two overlapping targets in the same layer still fail) — every visible interactive element (`button, .rsw-orb, #rsw-stick, [role=button], input[type=range], a[href]`) with its `getBoundingClientRect`, overlaps after ignoring ancestor pairs. Call it in every HUD/card state; `ok` must be `true`. |
| `__rsw.cardOpen()` | `true` while `body.card-open` is on (dialogue / radio / arrival / letter / mission card / ending). |
| `__rsw.options()` / `__rsw.setOption(id, value?)` | F12 options (unchanged). |
| `__rsw.openOptions()` / `__rsw.openHelp()` / `__rsw.helpAnswer()` | F12 options panel / help card / help model. |
| `__rsw.stageMid(mid, extra)` / `__rsw.stageLate(late, extra)` / `__rsw.stageSide(...)` / `__rsw.stageChoiceLedger(...)` | F8–F10 pre-state setters (save-state only). |
| `__rsw.pressUse()` / `__rsw.playerSwing()` / `__rsw.playerDodge()` / `__rsw.toggleOnFoot()` | real Use / Swing / Dodge / on-foot taps. |
| `__rsw.survival.hud.radioCall({title,line,body,objective,seconds,dismissLabel,onDismiss})` | opens the radio card (use with the real texts from `helpCardFor` / missions / late beats; `closeRadioCall()` closes it). |
| `__rsw.survival.hud.letter({...})` | letter sheet (Ruth). `closeLetter()` closes it. |
| `__rsw.survival.hud.setObjective(text, sub)` / `setWeek(info)` / `setGoal(text)` / `setRaidLine(text)` | HUD line pre-state for the top-band shots. |
| `__rsw.survival.hud.toast(text, secs)` | HUD toast (two-line centre check). |
| `#pause-radio-btn` | new Pause button: resumes and opens the radio/letter sheet. |

## Probe setup (same as F12)

1. `mkdir _f13_probe`; symlink every root entry except `index.html`; **copy**
   root `index.html` to `_f13_probe/index.html` (never symlink then write
   through) and patch the copy: `@media (pointer:fine){` →
   `@media (pointer:fine) and (min-width:99999px){`, and insert in `<head>`:
   `<script>(function(){var mm=window.matchMedia.bind(window);window.matchMedia=function(q){if(/pointer:\s*coarse/.test(q))return {matches:true,media:q,addEventListener:function(){},removeEventListener:function(){},addListener:function(){},removeListener:function(){}};return mm(q);};})();</script>`.
2. `_f13_probe/wrap.html` real file: `<iframe src="index.html" style="width:390px;height:844px;border:0">`.
3. `python3 -m http.server 3019` in the workspace root (background). pv host
   `https://pv-9d4fb51623a7-agent37-579dc133-6b6e-47b4-9a93-3b99ab7e5257.freebuff.site`.
4. Viewport: `page.setViewportSize({width:390,height:844})` for 390×844; new
   page with `{width:360,height:780}` for 360×780 (or CDP
   `Emulation.setDeviceMetricsOverride {width, height, deviceScaleFactor:1, mobile:true}`).
   The iframe size must match the viewport (write a second `wrap360.html` with
   a 360×780 iframe).
5. Fresh profile: goto root `index.html`, `localStorage.clear()`, goto wrap,
   wait `window.__rsw`, body `rsw-touch`, load screen fully gone
   (`__rswLoadScreen.dismiss()`), click `#survive-btn`,
   `__rsw.survival.hud.closeCards()`.
6. Shots: CDP `Page.captureScreenshot` clip `{x:0,y:0,width:<vw>,height:<vh>,scale:1}`.

## What to capture (per size 390×844 and 360×780)

Card types (real builders where cheap; for radio/letter/card pre-state use the
hook with the same text the game passes):

| card | how to open | shot |
|---|---|---|
| arrival | fresh start (the arrival card opens before play); or `__rsw.openArrivalCard()` | `f13_390_arrival.png` / `f13_360_arrival.png` |
| letter | `__rsw.openStoryPanel()` (or Pause → Radio) | `f13_390_letter.png` |
| radio | `survival.hud.radioCall({...})` with a `helpCardFor` call (title/line/body/objective from `__rsw.radioLog()` / `helpCardFor`); or wait for the Day 1 radio call | `f13_390_radio.png` |
| hunter (E4/E5) | `stageEarly`-style pre-state to the hunter beat + `pressUse` at the hunter (see F1/F3 evidence) — or `openNpcDialogue('hunter')` path via `stage`; read the card rect | `f13_390_hunter.png` |
| Nathan | pre-state `early:'nathan'` + Use on Nathan; `#npc-dialogue.open` | `f13_390_nathan.png` |
| council | `early:'council'` + Use on the council; `early:'council'` dialogue card | `f13_390_council.png` |
| Sam | `__rsw.stageMid('hide')` + Use at 1205 → `#npc-dialogue.late-card` | `f13_390_sam.png` |
| search | `early:'search'` / `__rsw.stageLate('resolve')` ledger card | `f13_390_ledger.png` |
| late cards | `__rsw.stageLate('checkpoints')` etc. + Use at the site (see F8 `_hooks.md`) | `f13_390_late_checkpoints.png`, `f13_390_late_resolve.png` |
| side cards | F10 `_hooks.md` board/relay/scrap | `f13_390_side_board.png` |
| ending | F11 `_hooks.md` resolve → ending card | `f13_390_ending.png` |

For every card record (in `playtest_state.json`):
`{ card, rect: #npc-dialogue or .sh-radio-card, bodyScroll: .dlg-body (scrollHeight, clientHeight), actionsCount: box.dataset.actions, buttons: [{text, w, h, top, bottom}], allInsideViewport, overlaps: __rsw.layoutAudit() }`.
Rules: card inside the viewport and below the top band; every button
`h >= 50`, inside the card and viewport; `bodyScroll.scrollHeight <= bodyScroll.clientHeight`
for arrival, letter, radio, hunter, Nathan, council, Sam, search and the late
cards (or record the exact overflow as a finding); `actionsCount <= 5` with
≤ 3 full-width primaries when `dlg-many`; `overlaps` empty.

HUD states:

| state | how | shot |
|---|---|---|
| day | play, `survival.hud.setObjective(...)`, `setWeek({value:'3 days'})` | `f13_390_day.png` (top band: haul, pause, plate, clock, week) |
| night raid | F7 `_hooks.md` raid at 1205 | `f13_390_night_raid.png` (5 orbs only) |
| build mode | `#build-btn` tap | `f13_390_build.png` |
| pause | `#pause-btn` tap | `f13_390_pause.png` (Radio button present) |
| map | Pause/play → `#rsw-map-btn` tap | `f13_390_map.png` (one sheet, no overlap with minimap) |
| kit | `#rsw-kit-btn` tap | `f13_390_kit.png` |
| options | Pause → Options | `f13_390_options.png` |

Counts to record:
- Orbs on screen in survival: visible `.rsw-orb` none of `#rsw-swing, #rsw-radio, #rsw-ollie, #rsw-walk`; visible = `#rsw-stick, #rsw-go, #rsw-use, #rsw-crouch, #rsw-dodge` + `#rsw-cycle`, `#rsw-reload` on the strip row. Use `__rsw.layoutAudit().rects` (or a direct rect read) to list them.
- `layoutAudit()` per state: `ok:true`, `overlaps: []`.
- Pause → `#pause-radio-btn` → letter sheet opens after resume.

## What counts as a finding

Any card where a button is under 50 px, outside the viewport, or needs an
inner scroll; any `__rsw.layoutAudit().overlaps` non-empty; any top-band
element leaving the safe area or touching another; more than 5 orbs; a hint or
rail button visible over a card (`body.card-open` must be on and the rects
hidden).
