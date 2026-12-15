# SWARM3 — Station baseline captures (pre re-aim fix)

Date: 2026-12-14 · Junction HEAD `93fc92e5f54d5e9cdf5550c7e4f4492dac8aa24f` ·
Spec baseline for `SWARM3_20261214_reaim.md` (stations #10, #8, #3, #9 +
control #1, plus #7 discoverability control). Captures taken **before** any
re-aim data fix. No code/data edits (this doc is the only repo write).

## Freeze proof (SHA-256, start = between sessions = end)

| File | SHA-256 (identical at all three checks) |
|---|---|
| `web/game.js` | `40C115AE077B6A78DBACA2F91E4957CC197B3F192C4237EA7272C2AE2A4F19EC` |
| `data/photo_spots.json` | `C30617BC482866D752FB709023969E3DA09FEA1784B6AF357E39C28423B5F6DD` |
| `web/photo_spots.js` | `6C4773D1629A280AFBB8A3EBFEAE41C4875282F4E8AE6F95B1C29B033C75B20D` |

`git status` on the three files: clean at end. Port 8173 free-checked before
starting; server killed and port re-verified free after each session and again
externally at the end (`serverPortFreeAfterKill: true` in both result JSONs).

## Method + one disclosed deviation

- One server at a time (`python -m http.server 8173`), headless Chromium
  (Playwright, SwiftShader), viewport **390×844**, touch enabled, fresh
  context each session. **No init-script seeding** (no `add_init_script`, no
  localStorage pre-seed) in either session.
- Entry: real click on the title screen's visible **Photo spots** button
  (`#title [data-cmp]`, screenshot `00_title.png`) → station #1. Advancing
  stations used `click()` on the same `[data-cmp]` panel handler (the button
  is hidden while comparing). `compareSpot` is **not** exposed on the
  `__rsw` probe (grep: only the `c`-key and `[data-cmp]` tap handlers call
  it), so no probe shortcut exists; the probe does expose `player`, `state`,
  `camera`, `town`, `ground()` and `photoTour()`, used for all numbers below.
- **Deviation:** the brief asked for ONE headless session. Session 1 captured
  all six compare stations, then its Playwright click on `#pause-btn` to exit
  compare timed out at click dispatch (element visible/stable; action never
  returned). The script's `finally` killed the server (port verified free)
  and hashes were re-verified unchanged. A second, short session — stamp test
  only, no compare re-captures — was then run sequentially on the same port
  pattern to complete the #9 stamp-reach check. Sessions were never parallel.
- Console/page errors: **0 / 0 in both sessions**. Headless SwiftShader ran
  at 2–3 fps (HUD readout) — phone performance is not established by this lane.

## Per-station baseline table

Probe values are from `__rsw.player` / `__rsw.camera` at screenshot time.
Camera bearing = compass bearing of the camera forward vector
(`atan2(fx, −fz)` from the camera matrix); it matched the record yaw to
0.0° at every station. Eye above ground = camera Y − `ground(player)` =
**1.65 m at all six stations**; FOV 75°, aspect 0.4621 (390×844) at all six.
`#cmp-info` DOM text was complete at every station; visually its right end
runs under the round time-of-day/photo buttons at 390 px (see screenshots).

| # | Probe eye (scene x, y) = record | player.h / cam bearing / record yaw | `#cmp-info` text (DOM, verbatim) | Screenshot + visual read |
|---|---|---|---|---|
| **1** (control) | (1109.9, −899.2) | 0.0° / 0.0° / 0 | “Photo spot 1 · Turner Lindsey south end (Turner Lane) · yaw 0 — north up Turner Lindsey · not stamped — ride here to stamp” | `station01.png` — near-empty grass field fills the frame; one small building cropped at the left edge; no road centreline, church or houses legible in the north vista. Discoverable (first tap) but compositionally weak as a control. |
| **3** | (26.1, −629.6) | 216.0° / 216.0° / 216 | “Photo spot 3 · Turner Lindsey 1295 at Coleman Drive · yaw 216 — south-west at the 1295 houses and shared drive · not stamped — ride here to stamp” | `station03.png` — **both built houses are in frame**: brown-roof house at left is cropped by the left frame edge; grey house right-of-centre is whole, red truck in front. Big tree centre. Built hero geometry reads better than the OSM-centroid 56.7° span predicts, but the left house is still edge-clipped in portrait. |
| **7** (control) | (−49.5, 1586.1) | 180.0° / 180.0° / 180 | “Photo spot 7 · Turner Lindsey north settlement · yaw 180 — south toward town · not stamped — ride here to stamp” | `station07.png` — south-bound road vista with pole line reads well; one house at the right edge; a tree canopy intrudes top-left. Reachable only on the 7th advance tap. |
| **8** | (2081.0, −2598.0) | 108.0° / 108.0° / 108 | “Photo spot 8 · US-72 strip, 16060 AL-2 · yaw 108 — east along the strip · not stamped — ride here to stamp” | `station08.png` — a large dark tree canopy dominates centre-right of frame; road runs away left; strip buildings are at most slivers at the right edge. **No legible north strip front in frame.** Subject-bearing check (re-aim §3): north-front proxy bears 36.8°, i.e. −71.2° from this yaw — outside the 39.0° portrait frame, consistent with the capture. |
| **9** | (2255.0, −2680.0) | 180.0° / 180.0° / 180 | “Photo spot 9 · US-72 strip, fuel station forecourt · yaw 180 — south into the forecourt · not stamped — ride here to stamp” | `station09.png` — **near-clip storefront fills the frame**: “BLUEBIRD” fascia and dark openings straight ahead, concrete forecourt below, a vehicle corner bottom-right. No canopy, pumps or price pylon visible. Confirms the re-aim lane: yaw 180° frames the Shell/store building (θ≈192°), the canopy proxy is behind (θ≈357.8°), eye 0.85 m from a footprint edge. |
| **10** | (2294.6, −2539.8) | 270.0° / 270.0° / 270 | “Photo spot 10 · Downtown Wheeler Street at Town Hall · yaw 270 — west along Wheeler · not stamped — ride here to stamp” | `station10.png` — road foreground, grass, two purple-canopy trees and a low dark wall/building centre-distance. **Town Hall is not recognisable in frame.** Subject-bearing check (re-aim §3): Town Hall centroid bears 117.2°, i.e. −152.8° from this yaw — behind the camera, consistent with the capture. |

Raw probe dumps: `%TEMP%\opencode\stationbase\results.json` (session 1) and
`stamp9.json` (session 2). Screenshots (390×844 PNG): `00_title.png`,
`station01.png`, `station03.png`, `station07.png`, `station08.png`,
`station09.png`, `station10.png`, `stamp9_centreline_foot.png` — all in
`%TEMP%\opencode\stationbase\` (outside the repo, per instructions).

## #9 stamp-reach test (session 2)

Method: title → touch-tap **Free skate** → `mode === 'play'`. Nearest
US-72 centreline computed in-page from `__rsw.town.roads` (scene frame):
foot **(2265.30, −2648.41)**, segment `United States Highway 72`
a=(2265.9, −2648.6) → b=(2261.3, −2647.1), t=0.13, distance from the #9
record (2255.0, −2680.0) = **33.23 m** (re-aim lane derived 33.34 m from UTM
records on the neighbouring segment — consistent). The player was then
teleport-stepped along that centreline line from −30 m to +30 m about the
foot (5 m steps, 400 ms dwell per step, heading along the segment) while the
game ran in play mode, so the game's own `photoTourStampCheck` evaluated
every frame — this is a stepped pass, not continuous input driving, and not
a direct write to the visited set.

Result — **a centreline pass does NOT stamp #9** (expected per re-aim lane):

- `photoTour()` before: `run: []`, life `visited: []`; after the pass: identical.
- Closest approach achieved: **33.23 m** at offset 0 (foot), vs
  `PHOTO_TOUR_RADIUS = 25` m → miss by 8.2 m. All 13 step distances:
  44.77 / 41.59 / 38.79 / 36.46 / 34.70 / 33.61 / **33.23** / 33.61 /
  34.70 / 36.46 / 38.79 / 41.59 / 44.77 (symmetric; min at the foot).
- Corroborating screenshot `stamp9_centreline_foot.png`: at the foot the HUD
  itself reads “◀ 33 m · Photo spot 9 · 0/10” in free skate on US-72.
- `station9Stamped: false` in both the run set and the lifetime set.

## Baseline verdict (pre-fix, for the re-aim slice to beat)

- **#10 FAIL as spec’d:** subject 152.8° behind the yaw; capture shows no
  recognisable Town Hall. Re-aim yaw 117° is the fix to verify next.
- **#8 FAIL as spec’d:** north strip fronts 71.2° off-yaw; capture is a tree
  canopy. Re-aim yaw 37° (fallback 7°) to verify against built fronts.
- **#3 PARTIAL:** both built houses visible, left house edge-clipped in
  portrait — better than the OSM proxy span suggested, still not the
  ≥10%-margin pass bar. Re-aim eye+yaw 243° (fallback 218°) to verify.
- **#9 FAIL as spec’d, twice:** near-clip storefront instead of canopy/pumps,
  and centreline pass misses the 25 m stamp disc by 8.2 m (33.23 m closest).
  Relocation B on the centreline (yaw 198°) fixes both on paper; capture to
  confirm pumps/sedan occlusion.
- **Controls:** #1 is one tap away but frames mostly empty grass north;
  #7 (7 taps) frames a legible south road vista. `#cmp-info` DOM text is
  complete everywhere, but at 390 px its tail is visually overlapped by the
  round HUD buttons — worth carrying into the re-aim proof bar.
- Zero console/page errors in both sessions; no stamp was earned by any
  compare visit (`not stamped` in every `#cmp-info`), as designed.
