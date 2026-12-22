# Playtest record — F4a combat feel and enemies

- Date: 2026-12-22
- Tester: Buffy (Freebuff cloud browser)
- Branch: `f4-combat-feel` off `f3-early-arc` (head `173405c9`); PR base `f3-early-arc` (retargets through the stack as F1, F2 and F3 land; nothing merged, never pushed to `feat/rogersville-skate-world`)
- Device / viewport: 390×844 iframe wrapper (`/_f4_probe/wrap.html`: copy of `index.html` + symlinks, probe-only patches, deleted after the run)
- Pointer: mouse clicks on the real orbs (`Swing`, `Fire`, `Reload`); `window.__rsw.playerSwing()` where the call is named as such
- Probe patches: `matchMedia('(pointer: coarse)')` forced true; the desktop `@media (pointer:fine)` hide rule for the touch rig removed; free camera third-person
- Start state: survival slice on the touch layout, Day 1 morning, player at spawn (26, −630) facing the road
- Hooks used (existing probes + the new drill): `__rsw.f4.start(kind,count,dist)`, `__rsw.f4.clear()`, `__rsw.f4.state()`, `__rsw.f4.hurt(amount,side)`, `__rsw.playerSwing()`, `__rsw.grantLiveFirearm('pistol')`, `__rsw.setSurvivalNeeds(...)`, `survival.hud.closeCards()`, `survival.hud.setDown(...)`
- Skills: `game-feel`, `game-ui-ux`, `pstack-agent-direction`. What each changed:
  - `game-feel`: melee feel numbers retuned for a 2× phone scale (hit-stop 30–110 ms, shake 0.16–0.52, `maxHitStop` 0.08 → 0.11, `maxTraumaAdd` 0.62 → 0.72), one short swing arc line at the hit frame, enemy wind-up hold (0.45 s, rust colour tell + ring), knockback `knockbackScale` 1.2 m/s per unit, heavy hit stagger 0.65 s, fall 0.25 s, down stay 0.9 s, player down 2.0 s.
  - `game-ui-ux`: visible reticle + soft aim lock (nearest target in a 25° cone within 14 m, soft turn 2.6 rad/s), Reload orb shown while a gun is out (44 px, label `Reload` / `…`), a fire tap on an empty gun reloads, red edge flash from the hit direction (420 ms), health number in the needs row (bold 15 px), `DOWN 2.0` readout.
  - `pstack-agent-direction`: plan before code, parallel split, evidence per fight, honest browser vs test split, this report.

State dump: `playtest_state.json`. Screenshot index: `README.md`. Latency note: `input_latency.md`. Tester notes: `tester_notes.md`.

## What the plan asks F4 to prove

> a fight on a phone reads: you see the wind-up, your swing lands with weight, a hit knocks the target back, you can dodge, and by day 3 you can own and fire a pistol without digging.

The loot-table and "own a pistol by day 3" parts are **not in this pass**: jesce's standing rule is that every change to guns and weapons is checked with him first. No gun number changed, no gun was added to the loot table, and the raider drops were not touched. The pistol in the gun run was held through the debug hook `__rsw.grantLiveFirearm('pistol')`.

## What was found about reload, before the fix

- `#rsw-reload` was hidden on the phone by `display:none` in **two** places: `body.rsw-touch.survival-mode #rsw-reload` in `web/touch_hud.js` **and** the same rule in `index.html`. The plan named only the first.
- The reload orb's tap was already wired to `rsw.playerReload()`; the orb was already limited to a gun being out.
- So on the survival slice a player with a gun could fire to empty and then had no way to reload at all.
- Second finding, not fixed here: the reload completes (1.25 s, label `…` → `Reload`) but refills nothing, because `slot.reserve` is never set anywhere: a gun's rounds live only in `slot.ammo`, and picking up rounds merges them into the magazine up to the cap (pinned by `tests/js/weapons_test.mjs`, "ammo capped at magazine"). Making reload refill needs a decision on how reserve ammo works — an ammo rule, so it waits for jesce (see the end of this file).

What was fixed: the `display:none` rule removed in both files, the orb styled as a 44 px touch target (`.rsw-empty` state for an empty gun), the label shows `…` while reloading, and a fire tap on an empty gun calls `weapons.reload()`.

## Scripted fights (all at 390×844, drill actors through the real combat code)

Each fight: `__rsw.f4.start(kind, count, dist)` → wait for a wind-up frame → screenshot; swing (`playerSwing`) until a hit lands → screenshot; keep swinging until `down` → screenshot.

| Fight | Weapon | Wind-up (state) | Hit (state) | Down (state) | Shots |
|---|---|---|---|---|---|
| 1 Hallow | Skateboard | `windup:true`, `windupT 0.4` | `hp 3 → 2`, `lastHit {melee, hits 1, hitStop 0.0585, trauma 0.324, knockback 5.04}`, `arc.visible true`, `t01 0.735` | `hp 0`, `down:true` | `f4_1hallow_*` |
| 2 Hallows | Skateboard | `windup:true`, `windupT 0.4–0.45` | `hits 1–2`, `hitStop 0.061–0.066`, `trauma 0.33–0.36` | both `hp 0`, `down:true` | `f4_2hallow_*` |
| 3 Hallows | Skateboard | `windup:true`, `windupT 0.4–0.45` | 3 hits, `trauma 0.34–0.36` | all three `hp 0`, `down:true` | `f4_3hallow_*` |
| 1 Raider | Pistol | `windup:true`, `windupT 0.4`, lock `{dist 8.5, angleDeg 0, kind raider, source drill}`, reticle `{on, locked}` at (196, 378) | shot 1: `hp 2 → 1`, `lastHit {gun, impact 1, knockback 2.88, hitStop 0.035, trauma 0.32}`, lock dist 8.64 | shot 2: `hp 0`, `down:true`, `kills 1`, lock `null` | `f4_raider_*`, `f4_gun_carry_reticle_lock.png` |
| 1 Shepherd | Pistol | `windup:true`, `windupT 0.4`, lock `{dist 9, angleDeg 0, kind shepherd}` | shot 1: `hp 3 → 2`, `lastHit {gun, knockback 2.88, hitStop 0.0315}`; shot 2: `hp 2 → 1` | shot 3: `hp 0`, `down:true`, `kills 1`, lock `null`, ammo 0/8 | `f4_shepherd_*` |

Notes on the shots:
- The Hallow shots show the creatures on the road in front of the player; the hit shots show the swing arc line across the foreground and the HP row losing a pip; the down shots show the fallen figures and the fading rust tell ring.
- The Shepherd is the dark-raincoat figure on the road ahead; the pistol lock ring sits on it. The survival hint chip covers part of the reticle in those three frames.
- The gun run's carried shot shows the weapon strip `Board | Pistol`, the Reload orb, the `Fire` orb (Swing becomes Fire), and the reticle locked on the raider at 8.5 m.
- In `f4_raider_hit.png` the raider's own shot lands at the same moment (health 100 → 91); the raider hit is in the state (hp 2 → 1).

## Gun run: carried pistol → completed reload on touch

| Step | Observed in the browser | State |
|---|---|---|
| Carry | `__rsw.grantLiveFirearm('pistol')`, strip `[skateboard:0, pistol:8]`, ammo 8/8, Reload orb `display:flex` 44×44 at (242, 628), label `Reload` | `playtest_state.json` → `gun_run.carried` |
| Reticle + aim lock | reticle `{on:true, locked:true, x:196, y:381}`, lock `{dist 8.5, angleDeg 0, kind raider, source drill}` | `f4_gun_carry_reticle_lock.png` |
| Fire | tap on the `Fire` orb / `playerSwing()`: ammo 8 → 7 → 6, raider hp 2 → 0, lock off when down (`lock: null`) | `f4_raider_hit.png`, `f4_raider_down.png` |
| Reload tap | mouse click on the Reload orb at (242, 628) (element at point `rsw-reload`): `reloading:true`, label `…`, ammo 6/8 | `playtest_state.json` → `gun_run.reload_on_touch.saw` |
| Reload done | `reloading:false`, label `Reload`, 2.24 s wall time on the 2–3 fps cloud browser (1.25 s game time) | `f4_gun_reload_done.png`, `reload_on_touch.done` |

Reload refills nothing (ammo stays 6/8): there is no reserve ammo to draw from (see "What was found about reload"). The control is reachable, labels its state and completes on touch.

## Damage feedback

| Step | Action | Observed | Shot |
|---|---|---|---|
| Edge flash | `__rsw.f4.hurt(8, 'left')` at health 100 | health 92; `#rsw-hit-edge` class `sh-on`, `data-side="left"`, background `linear-gradient(90deg, rgba(179,92,62,.62) 0%, rgba(179,92,62,.3) 20%, rgba(179,92,62,0) 56%)`; opacity 0.544 at capture; state `edge {deg: 90, side: 'left', bearingDeg: -90, ms: 420}` | `f4_damage_edge_left.png` (muted rust on the left edge) |
| Down state | `__rsw.f4.hurt(200, 'front')` | `downT: 2`, `downFired: true`, health 0, `#rsw-down` `sh-on` text `DOWN 2.0`; the main loop holds the sim while the readout counts down in real time; the HUD hides and the screen takes the dust-red down tint | `f4_down_state.png` (down frame), `f4_down_readout.png` (staged readout; the 2 s countdown is shorter than a cloud-browser screenshot) |
| Death card | after the 2 s | overlay `Day 1 — you went down · Your pack was empty — nothing to lose`; `#rsw-down` cleared (`downOn: false`, text empty) | `f4_death_card.png` |

The down readout was also seen live in a first capture as `DOWN 1.3` while counting down; the readout-clear on `finishRun('death')` was added because that first death-card frame showed `DOWN 1.3` on top of the card. The saved `f4_death_card.png` is from the fixed build (no overlap).

## Proven in the browser vs only by test

Seen in the browser (shots + state above):
- wind-up frame before any hit (enemy `windup:true`, `windupT 0.4–0.45`), hit frames (hp drop, `lastHit` with hitStop/trauma/knockback, swing arc visible), down frames (`hp 0`, `down:true`, fallen figure, lock off)
- 1/2/3 Hallow melee fights, raider and Shepherd gun fights, reticle + aim lock on a held gun, Reload orb on touch, reload start/complete on touch, empty-fire reload wiring exists (not tapped in the run)
- edge flash from the left, health number, down frame and death card

Proven only by test (`tests/js/f4_combat_test.mjs`, 15 checks; `tests/js/fun_smoke_test.mjs`, 4 F4 checks):
- **audio**: `kindCue` (Hallow `hollow-aggro`, raider `shot-pistol`, Shepherd `shot-rifle`) and the `act` cues are wired through `sound()`; recorded buffers only, no oscillators; the cloud browser has no sound
- **stagger and fall**: heavy hit (knockback ≥ 4.5 or impact ≥ 1.05) sets `staggerT` 0.65 s; downed target falls over `fallSec` 0.25 s and stays `downStaySec` 0.9 s; a light hit only pushes
- **Hallow** stops at noise (`noiseAge`); **raider** keeps 6–11 m; **Shepherd** holds 4–10 m and fires its rifle on its wind-up
- **aim lock turning** (`aimTurnRate` 2.6 rad/s toward the locked point) and the 25° cone / 14 m range / nearest-first order
- **wind-up before damage**: the first grab lands only after the 0.45 s hold; one hit per wind-up; a landed player hit interrupts the wind-up
- **dodge i-frames**: `tryDodge` → `iframeT` 0.28 s; `incomingDamage` while dodging returns `damage 0, dodged true`; cooldown 0.55 s
- **hunter three-hit rule** unchanged (`HUNTER_BEAT_HITS` 3; per-hit dialogue replies)
- **one reward path** unchanged: one `completeMission(` call site, one two-line plate write, no second reward writer; `combat_f4.js` never touches `rewardLog`
- **reload reachable on touch**: neither survival-mode `#rsw-reload` rule hides it, 44 px, tap → `playerReload`, shows only with a gun out, empty fire tap reloads
- **gun numbers unchanged**: pistol / shotgun / rifle numbers pinned in the test (pistol damage 32, ammo 8, reloadDur 1.25, etc.)
- **palette**: the F4a HUD block uses only muted rust `#B35C3E` and cream `#EDE3CC`; no pure black, no pure white
- **enemy models**: `hollow-swarm.glb`, `raider-night.glb`, `npc-shepherd.glb` all exist in `models/`; the drill figures use the shared story-figure builder and fall back to the shared stand-in figure if a GLB fails to load; no new art asset

## Scope notes

- The three enemy kinds live in the `combat_f4.js` drill (`__rsw.f4.start`) and run the real player attack, knockback, damage, dodge and gun-lock code. They are not yet hooked into the normal night spawns; that, the loot table and the "own a pistol by day 3" step are F4b and wait for jesce.
- The drill never writes rewards, journal entries or plates; F3's E1–E8, one plate writer, one reward path, journal, lighting, post and palette are untouched.
- F4 HUD additions are a new block in `web/survival_hud.js` plus three elements on `document.body` (`#rsw-hit-edge`, `#rsw-down`, `#rsw-reticle`); F3's hollow chip block is unchanged.

## Checks

- `node tests/js/f4_combat_test.mjs` → `f4 PASS (15 checks)`
- `node tests/js/fun_smoke_test.mjs` → 19 checks: **18 passed, 1 failed** (`late-use-no-choice`, the only known failure in `tests/js/fun_smoke_known_failures.json`); `--selftest` → 19 passed, `selftest OK`
- `python3 -m pytest tests -q` → **192 passed, 1 skipped**
- Existing suites re-run and unchanged: `weapons_test` PASS (gun numbers intact), `game_audio_test` 258, `aaa_swarm_integration_test` 57, `night_raider_feel_test` 23, `game_juice_test` 86, `missions_test` 25, `f3_early_arc_test` 13

## Known issues (not new)

- `late-use-no-choice` is still the only known smoke failure.
- F1 hint chip can overlay the reticle and the toast at the centre-right of the screen (visible in `f4_shepherd_*.png`); unchanged, not part of F4.
- Reload completes but refills nothing: no reserve ammo exists (see above). Not a regression; a reload design decision waits for jesce.

## Jesce calls

1. **Reload refill**: should picking up rounds with a gun held put the overflow into a reserve (reload draws from it), or should rounds stay capped at the magazine and reload stay cosmetic? No gun number changed either way.
2. **Guns in the loot table and normal spawns** (F4b): pistol in early days, shotgun later, rifle rare / raider drop, and the three enemy kinds hooked into the night spawns — waiting for jesce's word.
3. **Tuning sanity**: wind-up 0.45 s, heavy-hit threshold knockback ≥ 4.5 / impact ≥ 1.05, stagger 0.65 s, down 2.0 s, aim cone 25° / 14 m, edge flash 420 ms — flag any number he wants different before it lands in normal play.
