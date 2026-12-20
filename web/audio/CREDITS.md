# Recorded foley pack

Mobile-ready 44.1 kHz / 128 kbps MP3s used by `web/game_audio.js`.
The owner approved recorded Mixkit / CC0 foley on 2026-12-19. PR #299
shipped the first eight clips; this pack restores the car, bike, skate,
combat, wind, radio, traffic, and UI cues that were audible before that
change, using real recordings instead of synth beeps.

| File | What it is | Source | Licence |
|---|---|---|---|
| `skateboard_roll.mp3` | Skateboard rolling, crossfade-looped head segment (full take pulsed loud/quiet every 5 s) | [Mixkit 2101](https://mixkit.co/free-sound-effects/discover/skateboard-sliding-in-the-park-2101/) | Mixkit Free License |
| `footsteps.mp3` | Hiking boot footsteps on gravel | [Freesound 521588, Fission9](https://freesound.org/people/Fission9/sounds/521588/) (public HQ preview MP3) | CC0 1.0 |
| `door_creak.mp3` | Creaky door open (latch + creak) | [Mixkit 195](https://mixkit.co/free-sound-effects/discover/creaky-door-open-195/) | Mixkit Free License |
| `loot_rummage.mp3` | Searching / rummaging in a plastic container | [Mixkit 852](https://mixkit.co/free-sound-effects/discover/search-in-a-plastic-container-852/) | Mixkit Free License |
| `house_place.mp3` | Small wood plank pile drop | [Mixkit 3141](https://mixkit.co/free-sound-effects/discover/small-wood-plank-pile-drop-3141/) | Mixkit Free License |
| `hollow_growl.mp3` | Zombie monster growl | [Mixkit 1973](https://mixkit.co/free-sound-effects/discover/zombie-monster-growl-1973/) | Mixkit Free License |
| `heartbeat.mp3` | Slow heartbeat (low thumps) | [Mixkit 494](https://mixkit.co/free-sound-effects/discover/slow-heartbeat-494/) | Mixkit Free License |
| `night_ambience.mp3` | Night crickets near the swamp mixed with breeze through the trees | [Mixkit 1782](https://mixkit.co/free-sound-effects/discover/night-crickets-near-the-swamp-1782/) + [Mixkit 2427](https://mixkit.co/free-sound-effects/discover/breeze-through-the-trees-2427/) | Mixkit Free License |
| `car_engine_idle.mp3` | Honda CR-V idle engine, interior | [Freesound 369053, AndrewAlexander](https://freesound.org/people/AndrewAlexander/sounds/369053/) (public HQ preview MP3) | CC0 1.0 |
| `car_engine_drive.mp3` | Honda CR-V driving at speed | [Freesound 369045, AndrewAlexander](https://freesound.org/people/AndrewAlexander/sounds/369045/) (public HQ preview MP3) | CC0 1.0 |
| `car_horn.mp3` | Car horn | [Mixkit 718](https://mixkit.co/free-sound-effects/car-horn/) | Mixkit Free License |
| `car_door.mp3` | Car door slam | [Mixkit 1564](https://mixkit.co/free-sound-effects/car/) | Mixkit Free License |
| `car_crash.mp3` | Truck / vehicle crash impact | [Mixkit 1616](https://mixkit.co/free-sound-effects/crash/) | Mixkit Free License |
| `traffic_pass.mp3` | Fast car drive-by | [Mixkit 1538](https://mixkit.co/free-sound-effects/car/) | Mixkit Free License |
| `bike_roll.mp3` | Bike wheel spinning | [Mixkit 1613](https://mixkit.co/free-sound-effects/bike/) | Mixkit Free License |
| `bike_chain.mp3` | Bicycle pedal / chain tick | [Mixkit 1611](https://mixkit.co/free-sound-effects/bike/) | Mixkit Free License |
| `wind_loop.mp3` | Seamless generated wind bed (filtered noise, no tonal swell) | Generated in-repo 2026-12-20, replaces Mixkit 1175 loop whose tonal ~500 Hz swell + 1.5 s silence gap repeated as a bloop | Original |
| `radio_static.mp3` | Radio static | [Mixkit 2561](https://mixkit.co/free-sound-effects/radio/) | Mixkit Free License |
| `skate_ollie.mp3` | Skateboard drop / pop | [Mixkit 3095](https://mixkit.co/free-sound-effects/skateboard/) | Mixkit Free License |
| `skate_land.mp3` | Skateboard idle movement / landing | [Mixkit 3094](https://mixkit.co/free-sound-effects/skateboard/) | Mixkit Free License |
| `skate_bail.mp3` | Wood hard hit | [Mixkit 2182](https://mixkit.co/free-sound-effects/wood/) | Mixkit Free License |
| `grind_scrape.mp3` | Metallic scrape | [Mixkit 2799](https://mixkit.co/free-sound-effects/metal/) | Mixkit Free License |
| `melee_swing.mp3` | Punch through air | [Mixkit 2141](https://mixkit.co/free-sound-effects/punch/) | Mixkit Free License |
| `melee_hit.mp3` | Martial arts punch | [Mixkit 2047](https://mixkit.co/free-sound-effects/punch/) | Mixkit Free License |
| `gun_shot.mp3` | Gun shot | [Mixkit 1662](https://mixkit.co/free-sound-effects/gun/) | Mixkit Free License |
| `ui_tap.mp3` | Select click | [Mixkit 1109](https://mixkit.co/free-sound-effects/click/) | Mixkit Free License |

Mixkit Free License: free for commercial and personal use; attribution appreciated, not required.
Freesound 521588, 369053, and 369045 are published as CC0.

## Billy-approved CC0 foley (web/audio/foley/)

See `web/audio/foley/CREDITS.md` for the ten Freesound CC0 clips added
2026-12-20: skate_roll_asphalt, skate_ollie_pop, gravel_footsteps,
crowbar_impact, radio_static_crackle, alabama_night_ambience, gun_pistol,
gun_shotgun, gun_rifle, gun_reload.

Each new file was trimmed, faded, peak-limited, and loudness-normalized for phone
speakers, then encoded as 44.1 kHz / 128 kbps MP3.
Looping beds (`skateboard_roll.mp3`, `night_ambience.mp3`, `car_engine_idle.mp3`,
`car_engine_drive.mp3`, `bike_roll.mp3`, `wind_loop.mp3`, `radio_static.mp3`,
`traffic_pass.mp3`) are kept short and looped in WebAudio.
| `blood_scott_buckley.mp3` | Soundtrack: 'Blood' by Scott Buckley (streamed loop, re-encoded 96 kbps / -16 LUFS) | [Scott Buckley](https://www.scottbuckley.com.au/library/blood/) | CC BY 4.0 |

'Sleep' by Scott Buckley - released under CC-BY 4.0. www.scottbuckley.com.au
'Cobalt' by Scott Buckley - released under CC-BY 4.0. www.scottbuckley.com.au
