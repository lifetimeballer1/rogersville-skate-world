# F8 browser evidence hooks (phone rig, 390×844)

Branch `f7-nights-ten-days` working tree (merge of PR #380 + F8 fixes). The parent agent runs the evidence pass; this file lists the exact hooks and script. **No `anywhere: true` is used anywhere in the game code**: every late beat below is a real Use at the site plus a card tap.

## Probe setup (same as F7)
1. `mkdir _f8_probe`; symlink every root entry EXCEPT `index.html`; COPY root `index.html` to `_f8_probe/index.html` as a REAL file (never a symlink) and patch the copy: `@media (pointer:fine){` → `@media (pointer:fine) and (min-width:99999px){`, plus the coarse-pointer `matchMedia` override script at the top of `<head>` (same snippet as F7).
2. `_f8_probe/wrap.html` (real file): `<iframe src="index.html" style="width:390px;height:844px;border:0;display:block">`.
3. Port 3019 server (`python3 -m http.server 3019` at repo root if not running); `cloud_show_dev_server(3019)`; `preview {action:'open', mode:'browser', url:'https://<pv-host>/_f8_probe/wrap.html'}`; frame = `page.frames().find(fr => /_f8_probe\/index\.html/.test(fr.url()))`.
4. Fresh profile: `goto https://<pv-host>/index.html`, `localStorage.clear()`, goto wrap, poll `typeof window.__rsw === 'object'` + `rsw-touch`, dismiss `#load-screen` (`window.__rswLoadScreen.dismiss()`; wait until class `ready` is gone), click `#survive-btn`, wait, `__rsw.survival.hud.closeCards()`. Claim the lot with `__rsw.baseBuild().claimLot(__rsw.baseBuild().getLot())` (the raid/claim id used by `stageLate` paths).

## F8 hooks
| Hook | Returns / does |
|---|---|
| `__rsw.stageLate(late, extra = {}, flags = {})` | NEW. Sets `storyState.early='early-done'`, `mid='mid-done'`, `late` (e.g. `'none'`, `'checkpoints'`, `'council'`, `'pike'`, `'bounty'`, `'resolve'`, `'late-done'`) plus `extra` (e.g. `{ledgerFound:true}`, `{ledgerFound:true, nathanChoice:'silent'}`), persists, returns the arc state. Save state only — no action is chosen for the player. |
| `__rsw.midLate()` | `{mid, late, ledgerFound, ledgerRead, nathanChoice, toldNathanRuth, resolveChoice, mainDone, tollPath, pikeStance, ...}` |
| `__rsw.lateChoiceCard()` | the card object that the next Use would open (for a quick text check) |
| `__rsw.lateWorld()` | `{late, sealsVisible, roadblock, notice, posters, signs, ledger, pikeVisible}` — props in view flags |
| `__rsw.missionHud()` / `__rsw.missions()` | current mission plate ({id, arc, stage, ask, step, stepText, failForward, …}) and the mission data |
| `__rsw.storyState()` | story flags (early, letterHanded, ledger…) |
| `__rsw.setPlayerPos(x, y)` | teleport to a site |
| `__rsw.pressUse()` | the real Use button: at a site it opens the late choice card (`#npc-dialogue.open.late-card`) or reads the seal (observation only) |
| `__rsw.npcDialogueOpen()` | true while a choice card is open |
| `__rsw.closeStoryCards()` | closes radio call / cards |
| `__rsw.setDayProgress(p)` / `__rsw.setSurvivalDay(day)` | clock controls (not needed for F8 except day display) |
| `__rsw.grantResources({ chits: 8 })` | top-up wallet chits if the pay branch is wanted (state clearly in evidence) |
| `__rsw.inventory` | wallet object (`inventory.chits`, …) |
| `__rsw.survival.hud` | `closeCards()`, `closeRadioCall()`, intro/radio card DOM |
| `__rsw.player`? | use `__rsw.state ?` not exposed — health via `document` HUD (`#sh-need-health .sh-v` or `__rsw.f4`) or `__rsw.survival.hud`; the cleanest health read is the HUD health row text in `#rsw-survival-hud`. |

## Site coordinates (F8 moved; all outside every hazard radius)
- `HIGHWAY_72_EAST` (2232, -2482) — seal pad on Highway 72 east; `HIGHWAY_72_WEST` (-224, -1718); third seal at `TOLL_CHECKPOINT`.
- `TOLL_CHECKPOINT` (2276, -2690) — Redrock Fuel edge (fire r 9 / toxin r 7 at 2255,-2680).
- `BOUNTY_SITE` = `BOUNTY_MARKER` (2306, -2589) — Town Hall board edge (ledger fire r 8 at 2312,-2568).
- `PIKE_SITE` (2190, -2666) — Strip storefront edge (was 2180,-2650; fire r 10 / noise r 12; now 18.9 m from the Strip centre, 6.9 m clear of the nearest hazard). Pike prop + `pikeVisible`.
- `LEDGER_SITE` (2362, -2532), `LEDGER_MARKER` (2361, -2531) — Cypress Vault edge (electric r 6 at 2352,-2518).

## Card DOM
`#npc-dialogue.open.late-card` → `h2` (card name), `p` (prompt), buttons `button[data-late-choice="<id>"]` (text is `"1. …"`), last button `"Walk away"`.
Choice ids per beat: `checkpoints`: `pay`, `run`, `ally`, `criminal`; `council`: `read-notice`; `pike`: `contradict`, `play-along`, `leave` (or `pike-signs`: `pike-leave` when Pike is dead/gone); `bounty`: `read-bounty`; `resolve` before ledger: `ledger-open` → `read-ledger`; after ledger: `tell-nathan` / `keep-silent`; resolve: `confront`, `families`, `cut`, `leave`.
Radio call cards (non-modal, top of HUD): title `HIGHWAY 72 · TOLL SEAL`, `TOWN HALL BOARD · COUNCIL NOTICE`, `WATERLOO BOUNTY POSTER`, `CYPRESS VAULT · TOLLMEN LEDGER` (Ruth reveal: line `Ruth Bell died 3 October — before Eli arrived.`, body ends `Ruth Bell is in the ledger.`), `NATHAN · RUTH` (after `tell-nathan`), `MAIN STORY COMPLETE · FREE ROAM` (after the resolve). Dismiss with the card's button (`Got it` / `Close the ledger` / `Go on` / `Keep riding`) or `__rsw.survival.hud.closeRadioCall()`.

## L1→L6 script (real Use + card taps only)
1. **L1 seals**: `__rsw.stageLate('none')` → `setPlayerPos(2232, -2482)` → wait a frame (tick observes the seal site → `seals`; radio card `HIGHWAY 72 · TOLL SEAL` opens). Shot: seal prop + card (`lateWorld().sealsVisible` > 0; turn the camera toward the seal if needed). Dismiss the card. Standing at a seal site advances `seals` → `checkpoints`; mission L1 completes on the transition (card `.sh-mission` may appear — record `missionHud()`).
2. **L2 checkpoint**: `setPlayerPos(2276, -2691)` → `pressUse()` → card `REDROCK TOLL CHECKPOINT` (4 choices + Walk away) → shot. Zero-chits fail-forward: with `inventory.chits === 0` tap `pay` → card stays open, toast `No chits. Run the checkpoint or leave.` → shot. Then tap `ally` (or grant chits and tap `pay`; `run` needs the skate at ≥ 4.5 m/s through the 18 m gate) → advances to `council`; radio card `TOWN HALL BOARD · COUNCIL NOTICE`.
3. **L2 notice / L3 Pike**: `setPlayerPos(2306, -2589)` → `pressUse()` → card `TOWN HALL BOARD · COUNCIL NOTICE` → tap `[data-late-choice="read-notice"]` → advances to `pike`. Before Pike: read health (HUD health row) → `setPlayerPos(2190, -2667)` → wait 30 s (loop `await new Promise(r=>setTimeout(r,1000))` × 30 with `__rsw.stepGame(0.25)` each second inside one evaluate) → read health again → `healthAfter === healthBefore` (no hazard at PIKE_SITE); shot at the stop showing Pike (`lateWorld().pikeVisible === true`) → `pressUse()` → card `VERNON PIKE · ROADSIDE STOP` (contradict / play-along / leave) → shot; tap `contradict` or `leave`.
4. **L4 bounty**: `setPlayerPos(2306, -2589)` → `pressUse()` → card `WATERLOO BOUNTY POSTER` → shot; tap `read-bounty` → advances to `resolve`; radio card `WATERLOO BOUNTY POSTER`.
5. **L5 ledger + Ruth reveal + tell-Nathan**: `setPlayerPos(2361, -2531)` → `pressUse()` → card `CYPRESS VAULT · TOLLMEN LEDGER` (one button `Read the Tollmen ledger`) → shot; tap `read-ledger` → Ruth reveal radio card `CYPRESS VAULT · TOLLMEN LEDGER` (shot), then the `ledger` card opens (tell-nathan / keep-silent) → shot; tap `tell-nathan` → scene radio card `NATHAN · RUTH` (shot; state `toldNathanRuth: true`, `nathanChoice: 'tell'`). (Dead-Nathan / no-letter fail-forward: the card shows only `keep-silent` and says `Nathan is gone.` / `The letter never reached Nathan.` — shot optional.)
6. **L6 resolve**: after the scene card is dismissed, `pressUse()` at `PIKE_SITE` → card `THE ROAD · RESOLVE` (confront / families / cut / leave) → shot; tap `confront` → `late='late-done'`, `mainDone: true`, radio card `MAIN STORY COMPLETE · FREE ROAM` → shot; `missionHud().id === 'L6'`, `state.mode` stays `play` (free roam, no game over). L6 mission completes on `late-done`.
7. **Four resolve branches**: for each of `confront`, `families`, `cut`, `leave`: `stageLate('resolve', {ledgerFound:true, nathanChoice:'silent'})`, `setPlayerPos(2190,-2667)`, `pressUse()`, tap `[data-late-choice="<choice>"]`, dump `{choice, midLate: __rsw.midLate(), missionHud: __rsw.missionHud()}` → `resolve_branches.json` (4 entries, each `late: 'late-done'`, `mainDone: true`, `resolveChoice: choice`).
8. **L2-L6 mission cards**: after each beat, wait ~0.5 s and if `.sh-mission` is open take a shot (e.g. `f8_l1_mission_card.png`) and press `Continue`; record `missionHud()` before/after each beat in `playtest_state.json` (`id`, `step`, `failForward`).

## Shots wanted (`docs/evidence/fun_f8/`)
`f8_l1_toll_seal_prop.png`, `f8_l2_checkpoint_card.png`, `f8_l2_no_chits_failforward.png`, `f8_l3_pike_card.png` (+ `f8_pike_scene_no_health_lost.png`), `f8_l4_bounty_card.png`, `f8_l5_ledger_open_card.png`, `f8_l5_ruth_reveal_card.png`, `f8_l5_tell_nathan_card.png` (+ `f8_l5_nathan_scene.png`), `f8_l6_resolve_card.png`, `f8_l6_ending_card.png`, `f8_l1_mission_card.png` (if shown). Every card shot must show all its buttons on screen at 390×844 (no scroll): check `#npc-dialogue` `getBoundingClientRect()` (bottom ≤ 844, `scrollHeight <= clientHeight`) and each button `min-height >= 46`.

## Known state caveats
- The 0-chit pay tap needs `inventory.chits === 0` (fresh save has 0). `grantResources({chits: 8})` if the `pay` branch is wanted instead of `ally`.
- `run` (skate at speed) and `criminal` are tested headless; in the rig use `pay`/`ally`/`criminal` as available.
- `#load-screen` may cover the game if not dismissed after class `ready`.
- Cloud browser ~2 fps: keep each preview_playwright call under 110 s; poll inside one `frame.evaluate`.
