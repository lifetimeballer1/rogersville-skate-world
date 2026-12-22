# F4 evidence — combat feel and enemies (F4a)

- `playtest_f4.md` — playtest record: what was done, what was seen in the browser, what is proven only by test.
- `playtest_state.json` — state dump per fight (wind-up, hit, down), the gun run (lock, reticle, reload on touch), the damage feedback and the `not_proven_here` list.
- `input_latency.md` — input latency note (what the cloud browser can and cannot measure).
- `tester_notes.md` — three plain notes on "did it feel like a hit" (written from the shots and state, not a human panel).
- Screenshots: 390×844 PNG of the game iframe (`Page.captureScreenshot`, clip `{x:0, y:0, width:390, height:844}`), taken in the Freebuff cloud browser on a cache-busted copy of `index.html` (`/_f4_probe/`, symlinks to the same files; removed after the run).

## Scripted phone fights (melee: skateboard, 1 / 2 / 3 Hallows)

| Fight | Wind-up | Hit | Down |
|---|---|---|---|
| 1 Hallow | `f4_1hallow_windup.png` | `f4_1hallow_hit.png` | `f4_1hallow_down.png` |
| 2 Hallows | `f4_2hallow_windup.png` | `f4_2hallow_hit.png` | `f4_2hallow_down.png` |
| 3 Hallows | `f4_3hallow_windup.png` | `f4_3hallow_hit.png` | `f4_3hallow_down.png` |

## Gun run (pistol held via the debug hook, raider at 8.5 m)

| Step | Screenshot |
|---|---|
| Pistol carried, reticle locked on the raider | `f4_gun_carry_reticle_lock.png` |
| Raider wind-up (rust tell ring, lock on) | `f4_raider_windup.png` |
| Pistol hit (raider hp 2 → 1) | `f4_raider_hit.png` |
| Raider down (hp 0, fallen, lock off) | `f4_raider_down.png` |
| Reload orb reachable on touch (44 px, `Reload`) | `f4_gun_reload_orb_tap.png` |
| Reload completed on touch (label back to `Reload`) | `f4_gun_reload_done.png` |

## Shepherd fight (pistol, 9 m)

| Step | Screenshot |
|---|---|
| Wind-up (lock on, rust ring) | `f4_shepherd_windup.png` |
| Hit after shot 1 (hp 3 → 2) | `f4_shepherd_hit.png` |
| Down after shot 3 (hp 0, fallen, lock off) | `f4_shepherd_down.png` |

## Damage feedback

| Step | Screenshot |
|---|---|
| Red edge flash from the left (muted rust on the left edge, health 92) | `f4_damage_edge_left.png` |
| Down frame (HUD hidden, dust-red screen, sim held) | `f4_down_state.png` |
| Down readout `DOWN 2.0` (staged readout, see `playtest_f4.md`) | `f4_down_readout.png` |
| Death card after the 2 s down state (readout cleared) | `f4_death_card.png` |

## Read this with the shots

- The wind-up ring is drawn at the figure's feet and is small at 3–9 m; in the wind-up shots it is partly behind the player or the hint chip, and it reads best in the down shots.
- `f4_shepherd_*.png`: the survival hint chip (`Hint: Step on the board ahead`) sits on top of the reticle in these three frames. The reticle ring is still visible around the target.
- `f4_raider_hit.png`: the raider's own shot landed at the same moment (health 100 → 91); the hit state is in `playtest_state.json` (raider hp 2 → 1, `lastHit` gun hits 1).
- `f4_down_readout.png` is staged: the screenshot call on the cloud browser takes about 2 s, so the real 2 s countdown was read from the DOM instead (`DOWN 2.0`, `sh-on`).
- Audio, stagger, noise stop, raider keep-distance, Shepherd patrol and aim-lock turning are proven by test, not by a browser screenshot (see `not_proven_here` in `playtest_state.json`).
