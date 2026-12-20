# Rogersville Skate World: CC0 foley pack

Shipped in `web/audio/foley/` and played by `web/game_audio.js`. Billy approved
these ten real Freesound recordings for the game.

All six sounds are real field recordings from Freesound, each marked Creative Commons 0 (CC0 1.0) on its source page.
The files are Freesound's public HQ preview MP3s (128 kbps), because downloading the originals requires a login.
Processing: trimmed, gentle fade in/out, loudness-normalized (ffmpeg loudnorm, -16 LUFS target), exported as 44.1 kHz stereo 192 kbps MP3. No synthesis.

| # | Preview file | Source title | Creator | License | Source URL | Segment used |
|---|---|---|---|---|---|---|
| 1 | skate_roll_asphalt.mp3 | skate board rolling ("Skate board on raod, close up... #1:35 straight rolling") | bruno.auzet | CC0 1.0 | https://freesound.org/s/836284/ | 1:39.1 to 1:43.6 of the straight-rolling section |
| 2 | skate_ollie_pop.mp3 | skateboard ollie | nolimitkid | CC0 1.0 | https://freesound.org/s/515229/ | whole clip |
| 3 | gravel_footsteps.mp3 | Hiking Boot Footsteps on Gravel | Fission9 | CC0 1.0 | https://freesound.org/s/521588/ | whole clip (4 steps); boosted +8 dB with a -1.5 dB peak limiter to -17.9 LUFS after Billy approved it (previous -22.3 LUFS version saved as alternates/gravel_footsteps_original_-22LUFS.mp3) |
| 4 | crowbar_impact.mp3 | Heavy Metal Thud on Ground | 7of9Designs | CC0 1.0 | https://freesound.org/s/640204/ | 0.10 to 0.76 s |
| 5 | radio_static_crackle.mp3 | Walkie_Talkie_Static.aif | crcavol | CC0 1.0 | https://freesound.org/s/154654/ | 1.2 to 4.6 s |
| 6 | alabama_night_ambience.mp3 | AMBSubn-Summer_Neighborhood at Night, crickets, trains, passing traffic, Gampa and Gandy's Porch_QCF_Tarrant City Alabama | treytatum3 | CC0 1.0 | https://freesound.org/s/808534/ | 2:01 to 2:05.5 |

Alternate melee takes (CC0): alternates/crowbar_impact_fs862892_tinny_ding.mp3 from "Crowbar hits and dings" by lreeve, https://freesound.org/s/862892/ ; raw/alt_crowbar_vs_crowbar_fs178874_Hanbaal.mp3 from "big crowbar vs little crowbar" by Hanbaal, https://freesound.org/s/178874/

Combined reel: /workspace/rsw-foley-preview.mp3 (order 1 to 6, 0.6 s silence between clips)

## Gun sounds (added after Billy approved the first 6)

All four are real recordings from Freesound, each marked Creative Commons 0 (CC0 1.0) on its source page. Computer-generated or simulated gun sounds on Freesound (e.g. "Computer-generated handgun", balloon/party-popper simulations) were skipped.
Same processing: trimmed, gentle fades, loudnorm, 44.1 kHz stereo 192 kbps MP3. Sources are Freesound HQ preview MP3s.

| # | Preview file | Source title | Creator | License | Source URL | Segment used |
|---|---|---|---|---|---|---|
| 1 | gun_pistol.mp3 | Pistol lyd.WAV ("Shot of real pistols shooting outside", Vestland, Norway) | Mathias2002 | CC0 1.0 | https://freesound.org/s/553820/ | one shot at 8.40 s, 2.05 s incl. outdoor tail |
| 2 | gun_shotgun.mp3 | shotgun shoot ("I went shooting earlier and recorded... a shotgun") | MrGungus | CC0 1.0 | https://freesound.org/s/773873/ | whole clip, 1.23 s |
| 3 | gun_rifle.mp3 | Rifle Shots ("Shots from a Sako85 Hunting Rifle") | bananplyte | CC0 1.0 | https://freesound.org/s/452154/ | first shot, 0 to 1.43 s |
| 4 | gun_reload.mp3 | Pump Action Shotgun ("A few pumps of a Mossberg 12 Gauge shotgun") | awrmacd | CC0 1.0 | https://freesound.org/s/387190/ | one pump cycle (back + forward rack), 1.40 to 2.90 s |

Alternates (CC0): alternates/gun_shotgun_fs544676_booming_echo.mp3 from "Shotgun 02.wav" ("A shotgun sound with some echo") by Clueless79, https://freesound.org/s/544676/ ; raw/alt_gun_pistol_fs427592_michorvath.mp3 from "9mm pistol shot" by michorvath, https://freesound.org/s/427592/

Combined gun reel: /workspace/rsw-gunshots-preview.mp3 (Pistol, Shotgun, Rifle, Reload, 0.6 s silence between clips)
