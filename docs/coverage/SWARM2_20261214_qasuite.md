# QA Suite run 2 — Phases A–K + M1/M2 (2026-12-14, single session)

Runner: one headless Chromium session total (390×844, touch, iPhone Safari
UA, SwiftShader — **all fps below are SwiftShader software-render, not
phone**), repo served by one child `python http.server` on 127.0.0.1:8813,
killed in `finally` (port verified free at exit). Runner:
`%TEMP%\opencode\qasuite_run.py`; evidence: `%TEMP%\opencode\qasuite\`
(`results.json`: 79 PASS / 7 FAIL / 2 UNVERIFIED raw script checks; 24
screenshots in `shots\`). Hard harness rules held: **no `addInitScript`
anywhere** (storage seeded only via single post-load `evaluate`s / game
defaults, reloads were bare `page.reload()`), every build placement aimed
via `base.getGhost().valid` **before** any tap (see D/G), browser + server
closed in `finally`. No Blender, no repo code edits.

## Preflight (frozen tree)

- HEAD `9a35bbd70125a5d0bc09fb3ec959972bb011d2b5` start = end.
- sha256[:16] start = end: `web/game.js 86759ba6c56d581a`,
  `web/scavenge.js 39285589f52c1885` (crate fix `wood/wood` @:190),
  `web/photo_spots.js 6c4773d1629a280a`, `web/base.js e47603f986add05a`,
  `index.html 3e6c0d385d0d972f`.
- Dirty at start: 7 pre-existing untracked `docs/coverage/SWARM2_*` files
  from other lanes (unchanged during run; this report adds one more).
- **Console/pageerror/requestfailed/http≥400 errors: 0.** (Two
  `ConnectionResetError` tracebacks in the runner's server log during
  reloads are client-abort socket noise, no HTTP error response.)
- Server port 8813 free at exit; hash start = hash end (single-tree).

## Per-phase verdicts

| Phase | Verdict | Evidence (numbers) |
|---|---|---|
| A Title | **PASS** (adjudicated*) | `Begin·Survival` 324×54, `Skate·2:00`/`Free skate`/`Photo spots`/`Credits` 324×46 — all ≥44px. Credits shot `A_credits.png`: USGS 3DEP lidar, **OpenStreetMap** ODbL, US Census, Kenney City Kit Suburban, Quaternius Ultimate Nature, three.js. |
| B Timed | **UNVERIFIED** (harness) | Aborted on CDP `Input.touchStart wasn't found` (Playwright python CDP session) before W/ollie/manual/expiry ran. One-session rule obeyed, no rerun this slot. Timed suv switch later passed in E. Kickflip/manual/expiry remain on QA2 (`qa2c`, older tree) evidence only. |
| C Photo Tour | **PASS** (adjudicated*) | Teleport 30 m short south of spot 1 (1109.9,−899.2), no stamp at 30 m (>25 m radius); own-motion drive-in stamped: `run=[1]`, `rsw.photo.v1 {visited:[1]}`. Compare: spot1 cmp-info `✓ stamped`; C→spot2 (player parked 163.5,−670.9) `run [1]->[1]` (suppression holds), text `not stamped — ride here to stamp`; C→spot3 same. Exit restored pose (dx 0, dy 0.0042, dh 0 — all <0.01). Pause row shot `C_pause_row.png`: `Photo Tour — all 10 spots · 1/10 · best 1`. |
| D Free build+reload | **PASS** w/ Minor (below) | Ghost-valid-before-tap recorded for all 3 pieces (`getGhost().valid=true`, release point `elementFromPoint=CANVAS#c`). Methods: fence=mouse-click (tap miss, drag miss), campfire=tap, gate=tap; **no probe used**. Gate toggle: `{}`→`{"…: {gate\|3.25,6.5\|0:true}}`→`{"…:{}}`. After bare reload: pieces exactly `[fence,campfire,gate]` cells/hp restored, wallet `{wood15,cloth16,metal10}` = pre-reload, gateState restored. |
| E Survival boot+T6 | **PASS** (adjudicated*) | Natural Day-1 boot (after probe wallet reset to defaults, labelled): day1/skate, needs 100/100/80/80, objective `Pass the Rogersville town sign`, haul 0×6, wallet 10/6/2. Matrix all correct: D1 bike+ebike refused (`…unlocks on Day 2 — or reach Town Hall today.`), longboard/skate allowed; **D1 bike early-unlock after chain complete** (`objectives.progress()=1`, teleport-assisted, labelled); D2 bike+ebike allowed; D4 sedan refused Day 5; D5 car/police/taxi/atv allowed, pickup refused Day 7; D7 pickup+farm allowed, suv refused Day 8; D8 suv+trail allowed; timed suv + free pickup actual switches PASS (never locked). |
| F Scavenge (**M2**) | **PASS — M2 CLOSED** | 10 nodes dumped from scene InstancedMesh (`scavenge-*` matrices): 2×crate/2×fridge/2×toolbox/2×duffel/2×fuelcan. **First node tried — crate idx0 @ (1555.32,−2427.42) — `nearby()` non-null at its own coords**, prompt `Search the crate` / HUD `E / USE · Search the crate...` (shot `F_crate_prompt.png`, haul HUD zeroed). Hold real E: `banked 0→1`, `empty []→[0]`. **Crate post-fix pays wood: wallet wood 10→11** (crate pick `wood/wood`, node0 amount 1; transfer wood-haul→wallet, haul banked). Second hold: no delta. (Full k7 clear nodes 0–6 not run; first-node wood evidence only — code-derived k7 wallet 4w·1c·0m per economy re-derivation.) |
| G Survival build | **PASS** w/ Minor | In survival at placeholder site: fence=tap, campfire=tap (ghost-valid before), gate=mouse-click (tap miss), gate toggle flips twice as in D. Methods all real-pointer; survival palette regression PASS. |
| H Pacing | **UNVERIFIED** (partial) | `dayLengthFor(1,2,3,4,5,8)=[240,210,210,210,120,120]` PASS. Raid cadence via `isRaidNight()` probe: {3:F,4:T,5:F,6:F,7:T,8:F,9:F,10:T} = day≥4 every 3rd PASS. Dusk: cycle→0.79·240 progress 0.792, →0.81 progress 0.812 ≥ `SWARM_NIGHT_AT` 0.8 (phase Dusk), cycle restored. **Direct `raidStrength()` UNVERIFIED: not exposed on `__rsw`** (internal, `game.js:4714`); code formula `min(7,3+⌊(d−4)/2⌋)` gives d4=3,d6=4,d7=4,d8=5,d10=6,d12=7 — the QA-doc sequence `3,3,4,5,6,7,7` also mismatches its own 6-day list at d6. |
| I Death B+ | **PASS** (adjudicated*) | Known wallet (probe-set) wood11/cloth6/metal2 (largest=wood). `health=0` (probe) → `Day 1 — you went down`, `Lost 1 wood.`, `Run day 1 again`; wallet **wood10/cloth6/metal2**, `rsw.inventory.v1` saved = same. Re-enter: day1, health100, wallet unchanged (no 2nd deduction), `empty=[0]` stays, `nearby()=None` at F's crate. |
| J Survival reload | **PASS** | Bare reload (no re-seed): boot day=store day1; re-enter survival → day/wallet 10-6-2, emptied `[0]`, all 6 placed pieces (D+G), gateState, `objIndex 3 / progress 1` restored exactly from `rsw.survival.v1` + inventory/base stores. |
| K Closeout | **PASS** | Photo mode F on (`__rsw.photoMode=true`, shot) / Esc off. ToD T (free mode; T inert in survival by design): Golden luma 98.5, Dusk 45.5, Dawn 80.5, Noon 124.4. True RAF 9 frames/6 s ≈ **1.5 fps** vs HUD `0 mph · 4 fps` — SwiftShader only, M3 device point stands. Errors 0, hash end=start, port free. |

\* Adjudicated PASS = raw script FAIL was a harness expectation bug, fixed
by reading the recorded evidence: (A) credits spell it `OpenStreetMap`
(not literal `OSM`) — screenshot shows all rows; (C) pause-row check read
`innerText` of the wrong node — `C_pause_row.png` shows the row;
(E/I) wallet equality omitted the `version:1` key in the inventory object
— all values verbatim correct. Raw counts above keep the script's FAILs
visible; no re-run was spent on them.

## M1 / M2 closure

- **M2 CLOSED (player-path mechanism):** serialized node coords →
  `nearby()` non-null at the node's own coords → hold E → haul/banked +
  wallet delta, node locks emptied, second hold pays nothing. The QA2
  route-line scan missed because nodes sit off that line; scene-dumped
  coords hit on the first try.
- **M1 CLOSED (player-path, tap/commit; drag caveat below):** aimed taps
  (ghost valid first, `elementFromPoint=CANVAS`) and mouse clicks placed
  fence+campfire+gate in **both** free (D) and survival (G) with zero
  `basePlaceAt` probe use. Tap success 4/6 aimed attempts; misses fell
  back to mouse-click at the same valid ghost point in-session.

## Defects ranked

### Major (unproven, not confirmed product defects)
1. **B timed golden path unproven on this tree.** W-drive, touch-Go,
   charged ollie→kickflip, tail manual, expiry→`Skate again`@2:00 were
   not reached (harness CDP abort, phase B). Needs a B-only rerun next
   slot using `Input.dispatchTouchEvent` (or touchscreen tap-hold) for
   touch-Go. Prior QA2 evidence is older-tree.

### Minor
2. **Build drag aims but does not commit.** Release >10 px from pointer
   down never places (`game.js:4131-4136`: commit gated to ≤10 px /
   ≤350 ms tap) — observed in D (fence: ghost valid `true` at release
   cell, count 0→0) and G (gate). A phone user who drags to aim and
   releases gets nothing; tap-at-valid-ghost works. Discoverability
   issue, device retest advised. Two aimed taps also missed in-session
   (4/6 placed) — possibly >350 ms up-events under SwiftShader main-
   thread load; label harness/SwiftShader-possible.
3. **`raidStrength()` not probe-exposed** (`game.js:4714` internal), and
   the QA strategy's expected sequence disagrees with the code formula
   at Day 6 (spec 3 vs code 4). Cadence + bands are runtime-proven;
   S-cap values are code-read only.
4. **HUD fps ≠ true RAF persists** (M3): HUD 4 fps vs true 1.5 fps here
   (QA2 saw 12–19 vs 0.5–1.6). SwiftShader reading only; device check
   still owed. No phone/perf claim is made from this run.

### Cosmetic / notes
- Raw-script FAILs A/C/E/I (above) are harness expectation bugs, kept in
  `results.json` for audit; adjudications cite screenshots/values.
- Server-log `ConnectionResetError` ×2 during reloads (client abort on
  navigation) — no HTTP≥400, no page errors.

## Evidence manifest

- `%TEMP%\opencode\qasuite\results.json` — 88 checks, errors [], hashes,
  port/port-free, head start=end `9a35bbd…`.
- Shots (24): `A_title, A_credits, C_ridein, C_compare, C_pause_row,
  D_ghost_{fence,campfire,gate}, D_after_{fence,campfire,gate},
  E_survival_boot, F_crate_prompt, F_after_earn, G_ghost_{fence,campfire,
  gate}, G_survival_build, I_death, K_photo_on, K_tod_{Golden,Dusk,Dawn,Noon}`.
- Runner `%TEMP%\opencode\qasuite_run.py` (one session; servers/browser
  closed in `finally`; port 8813 verified free after).

## Bottom line

M1 and M2 are closed player-path on tree `9a35bbd`; C/D/E/F/G/I/J/K PASS
(adjudications noted), H partial (S-values probe-unavailable). **B-
UNVERIFIED is the one remaining suite hole** — a harness abort, not a
game failure — plus the standing device-only items (real phone/Safari
play, true fps, drag-aim discoverability). Beta proof bar still needs
that B rerun + the owner-device pass; SwiftShader evidence here proves
logic/DOM only.
